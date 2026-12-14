package tr.edu.siirt.fistik.web;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpServletResponseWrapper;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

/**
 * Statik dosyalar için tarayıcı önbelleği (Python sürümündeki app/web.py ile aynı kural).
 * <ul>
 *   <li>Sürüm numarası adreste olan dosyalar değişmez: {@code ?v=…} ya da {@code vendor/ad-1.2.3.js} → 1 yıl, immutable.</li>
 *   <li>Diğer {@code /static/**} dosyaları (logo, ikon) → 1 gün.</li>
 *   <li>Hata yanıtları (ör. olmayan dosya) önbelleğe alınmaz.</li>
 * </ul>
 * HTML ve API'ye dokunulmaz; onlara Spring Security "no-store" yazar. Başlık burada önceden yazıldığı için
 * Spring Security'nin önbellek başlığı statik dosyalarda devreye girmez.
 */
@Component
public class StatikOnbellek extends OncePerRequestFilter {

    static final String UZUN = "public, max-age=31536000, immutable";
    static final String KISA = "public, max-age=86400";

    static String politika(String yol, String sorgu) {
        if (yol == null || !yol.startsWith("/static/")) return null;
        String dosya = yol.substring(yol.lastIndexOf('/') + 1);
        boolean surumlu = (sorgu != null && sorgu.contains("v=")) || (yol.startsWith("/static/vendor/") && dosya.matches(".*\\d.*"));
        return surumlu ? UZUN : KISA;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest istek, HttpServletResponse yanit, FilterChain zincir)
            throws ServletException, IOException {
        String deger = politika(istek.getRequestURI(), istek.getQueryString());
        if (deger == null) {
            zincir.doFilter(istek, yanit);
            return;
        }
        yanit.setHeader("Cache-Control", deger);
        zincir.doFilter(istek, new HttpServletResponseWrapper(yanit) {
            @Override
            public void setStatus(int durum) {
                if (durum >= 400) setHeader("Cache-Control", "no-store");
                super.setStatus(durum);
            }

            @Override
            public void sendError(int durum) throws IOException {
                setHeader("Cache-Control", "no-store");
                super.sendError(durum);
            }

            @Override
            public void sendError(int durum, String mesaj) throws IOException {
                setHeader("Cache-Control", "no-store");
                super.sendError(durum, mesaj);
            }
        });
    }
}
