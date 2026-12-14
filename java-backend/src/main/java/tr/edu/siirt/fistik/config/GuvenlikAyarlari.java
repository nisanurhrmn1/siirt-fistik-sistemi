package tr.edu.siirt.fistik.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.nimbusds.jose.jwk.source.ImmutableSecret;
import jakarta.servlet.http.HttpServletResponse;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.convert.converter.Converter;
import org.springframework.http.HttpMethod;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.http.MediaType;
import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.authentication.AbstractAuthenticationToken;
import org.springframework.security.authentication.DisabledException;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.header.writers.ReferrerPolicyHeaderWriter.ReferrerPolicy;
import org.springframework.security.web.header.writers.StaticHeadersWriter;
import tr.edu.siirt.fistik.api.Yanitlar.HataYaniti;

import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.List;

/**
 * Kimlik doğrulama ve yetkilendirme.
 *
 * <ul>
 *   <li>Giriş {@code POST /api/v1/oturum/giris} ile yapılır; yanıt olarak imzalı bir JWT (HS256) döner.</li>
 *   <li>Sonraki isteklerde {@code Authorization: Bearer <token>} gönderilir; sunucu oturum tutmaz (stateless).</li>
 *   <li>Token'daki "rol" iddiası Spring rolüne çevrilir; uç noktalar {@code @PreAuthorize} ile korunur.</li>
 *   <li>Panel, Swagger, statik dosyalar ve sağlık kontrolü herkese açıktır; API'nin geri kalanı giriş ister.</li>
 * </ul>
 * Token header'da taşındığı ve çerez kullanılmadığı için CSRF koruması gerekmez.
 */
@Configuration
@EnableMethodSecurity
public class GuvenlikAyarlari {

    private static final Logger log = LoggerFactory.getLogger(GuvenlikAyarlari.class);

    /**
     * Arama motorunda görünecek herkese açık sayfalar; geri kalan her şey noindex alır. Başlık yanıt gönderilirken
     * yazıldığı için içeride yönlendirilen dosya adları da listededir ("/" → /index.html, /gizlilik → /gizlilik.html).
     * Bu .html adresleri canonical etiketiyle asıl adrese bağlanır.
     */
    /**
     * İçerik güvenlik politikası (app/web.py ile aynı): her şey yalnızca bu siteden yüklenir. Alpine.js ifadeleri
     * new Function ile çalıştığı için 'unsafe-eval' gerekir; satır içi betik yasaktır. API dokümanları kendi satır içi
     * betikleriyle gelir: bu adreslere CSP uygulanmaz.
     */
    static final String CSP = "default-src 'self'; script-src 'self' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; "
            + "img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; worker-src 'self' blob:; "
            + "manifest-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'";
    static final java.util.List<String> CSP_DISI = java.util.List.of("/docs", "/redoc", "/swagger-ui", "/openapi.json", "/v3/api-docs");

    static final java.util.Set<String> INDEKSLENEBILIR = java.util.Set.of("/", "/index.html", "/gizlilik", "/gizlilik.html",
            "/kullanim-kosullari", "/kullanim-kosullari.html");

    @Bean
    public PasswordEncoder sifreleyici() {
        return new BCryptPasswordEncoder();
    }

    /** İmza anahtarı .env'deki JWT_SECRET'tan; yoksa her açılışta rastgele üretilir (o zaman yeniden başlatmada oturumlar düşer). */
    @Bean
    public SecretKey jwtAnahtari(@Value("${fistik.jwt-anahtar:}") String anahtar) {
        byte[] bayt;
        if (anahtar == null || anahtar.isBlank()) {
            bayt = new byte[32];
            new SecureRandom().nextBytes(bayt);
            log.warn("JWT_SECRET tanımlı değil; geçici anahtar üretildi. Sunucu yeniden başlarsa kullanıcılar tekrar giriş yapmalı.");
        } else {
            bayt = anahtar.getBytes(StandardCharsets.UTF_8);
            if (bayt.length < 32) throw new IllegalStateException("JWT_SECRET en az 32 karakter olmalı.");
        }
        return new SecretKeySpec(bayt, "HmacSHA256");
    }

    @Bean
    public JwtEncoder jwtUretici(SecretKey anahtar) {
        return new NimbusJwtEncoder(new ImmutableSecret<>(anahtar));
    }

    @Bean
    public JwtDecoder jwtCozucu(SecretKey anahtar) {
        return NimbusJwtDecoder.withSecretKey(anahtar).macAlgorithm(MacAlgorithm.HS256).build();
    }

    @Bean
    public SecurityFilterChain guvenlikZinciri(HttpSecurity http, ObjectMapper json, JdbcTemplate jdbc) throws Exception {
        // Rol token'dan değil veritabanından okunur: yönetici rolü değiştirir veya hesabı pasifleştirirse
        // bu, token süresinin (8 saat) dolmasını beklemeden bir sonraki istekte geçerli olur.
        Converter<Jwt, AbstractAuthenticationToken> rolCevirici = jwt -> {
            String rol = jdbc.query("select role from users where id = ? and is_active", rs -> rs.next() ? rs.getString(1) : null,
                    Long.valueOf(jwt.getSubject()));
            if (rol == null) throw new DisabledException("Hesap pasif veya silinmiş.");
            return new JwtAuthenticationToken(jwt, List.of(new SimpleGrantedAuthority("ROLE_" + rol)), jwt.getSubject());
        };

        return http
                .csrf(c -> c.disable())
                // Yayın başlıkları (Python sürümündeki app/web.py ile aynı). Yalnızca tanıtım ve yasal sayfalar aramaya
                // açık; panel, API ve dokümanlar noindex. Kantar indikatörü Web Serial ile okunur; "serial" yalnızca bu siteye açık.
                .headers(h -> h
                        .referrerPolicy(r -> r.policy(ReferrerPolicy.STRICT_ORIGIN_WHEN_CROSS_ORIGIN))
                        .addHeaderWriter(new StaticHeadersWriter("Permissions-Policy",
                                "camera=(), microphone=(), geolocation=(), payment=(), usb=(), serial=(self)"))
                        .addHeaderWriter((istek, yanit) -> {
                            String yol = istek.getRequestURI();
                            if (!INDEKSLENEBILIR.contains(yol)) yanit.setHeader("X-Robots-Tag", "noindex");
                            if (CSP_DISI.stream().noneMatch(yol::startsWith)) yanit.setHeader("Content-Security-Policy", CSP);
                        }))
                .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(a -> a
                        .requestMatchers("/", "/index.html", "/redoc", "/redoc.html", "/docs", "/static/**", "/favicon.ico",
                                "/swagger-ui.html", "/swagger-ui/**", "/openapi.json", "/openapi.json/**", "/saglik", "/error")
                        .permitAll()
                        .requestMatchers(HttpMethod.POST, "/api/v1/oturum/giris", "/api/v1/oturum/demo-giris",
                                "/api/v1/oturum/hesap-talebi", "/api/v1/sorgu/uretici").permitAll()
                        .requestMatchers(HttpMethod.GET, "/api/v1/oturum/demo-hesaplar").permitAll()
                        // Kullanıcı yönetimi ayrıca adres düzeyinde de korunur: yetkisiz istek gövde doğrulamasına hiç ulaşmaz
                        .requestMatchers("/api/v1/kullanicilar/**", "/api/v1/kullanicilar").hasRole("ADMIN")
                        .requestMatchers("/api/**").authenticated()
                        .anyRequest().permitAll())
                .oauth2ResourceServer(o -> o
                        .jwt(j -> j.jwtAuthenticationConverter(rolCevirici))
                        .authenticationEntryPoint((req, res, e) -> yaz(res, json, HttpServletResponse.SC_UNAUTHORIZED,
                                "Oturum açmanız gerekiyor (oturum süresi dolmuş olabilir).")))
                .exceptionHandling(e -> e
                        .authenticationEntryPoint((req, res, ex) -> yaz(res, json, HttpServletResponse.SC_UNAUTHORIZED,
                                "Oturum açmanız gerekiyor."))
                        .accessDeniedHandler((req, res, ex) -> yaz(res, json, HttpServletResponse.SC_FORBIDDEN,
                                "Bu işlem için yetkiniz yok" + rolAciklamasi() + ".")))
                .build();
    }

    private static String rolAciklamasi() {
        var a = org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();
        if (a == null) return "";
        return a.getAuthorities().stream().map(y -> y.getAuthority().replaceFirst("^ROLE_", "")).findFirst().map(r -> {
            try {
                return " (rolünüz: " + tr.edu.siirt.fistik.alan.UserRole.valueOf(r).getAd() + ")";
            } catch (IllegalArgumentException e) {
                return "";
            }
        }).orElse("");
    }

    private static void yaz(HttpServletResponse res, ObjectMapper json, int durum, String mesaj) throws IOException {
        res.setStatus(durum);
        res.setContentType(MediaType.APPLICATION_JSON_VALUE);
        res.setCharacterEncoding("UTF-8");
        json.writeValue(res.getWriter(), new HataYaniti(mesaj));
    }
}
