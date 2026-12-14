package tr.edu.siirt.fistik.web;

import jakarta.servlet.ServletRequest;
import jakarta.servlet.ServletRequestWrapper;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.net.InetAddress;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Deneme sınırları için istemcinin gerçek IP adresi.
 *
 * <p>Spring'in {@code forward-headers-strategy=framework} ayarı {@code X-Forwarded-For} başlığının <b>ilk</b> (en soldaki)
 * değerini alır; o değeri istemci kendisi yazabildiği için IP sınırı sahte başlıkla atlatılabiliyordu. Burada:
 * <ul>
 *   <li>Ham istek okunur (Spring'in sarmaladığı isteğin altındaki asıl bağlantı).</li>
 *   <li>Bağlantı güvenilir bir vekilden (yerel ya da özel ağ adresi: Render'ın yük dengeleyicisi) gelmiyorsa
 *       başlıklara hiç bakılmaz, bağlantı adresi kullanılır.</li>
 *   <li>Geliyorsa zincir <b>sağdan</b> okunur: vekillerin eklediği son {@code vekilSayisi} değerden ilki istemcidir.
 *       İstemcinin sola eklediği sahte değerler hiç okunmaz.</li>
 * </ul>
 * Ayarlar: {@code fistik.istemci-ip.vekil-sayisi} (varsayılan 1), {@code fistik.istemci-ip.baslik} (doluysa ve vekilden
 * geliyorsa önce bu başlık, ör. vekilin üzerine yazdığı {@code True-Client-IP}). Ölçüm: yöneticinin {@code /api/v1/yonetim/istemci-adresi}.
 */
@Component
public class IstemciAdresi {

    private final int vekilSayisi;
    private final String baslik;

    public IstemciAdresi(@Value("${fistik.istemci-ip.vekil-sayisi:1}") int vekilSayisi,
                         @Value("${fistik.istemci-ip.baslik:}") String baslik) {
        this.vekilSayisi = Math.max(1, vekilSayisi);
        this.baslik = baslik == null ? "" : baslik.strip();
    }

    public String coz(HttpServletRequest istek) {
        HttpServletRequest ham = ham(istek);
        String baglanti = ham.getRemoteAddr();
        if (!guvenilirVekil(baglanti)) return baglanti;
        if (!baslik.isEmpty()) {
            String deger = ham.getHeader(baslik);
            if (deger != null && !deger.isBlank()) return deger.strip();
        }
        List<String> zincir = zincir(ham);
        if (zincir.isEmpty()) return baglanti;
        return zincir.get(Math.max(0, zincir.size() - vekilSayisi));
    }

    /** Yönetici tanı ekranı için: istemcinin kendi isteğinde ham olarak ne geldi. */
    public Map<String, Object> tani(HttpServletRequest istek) {
        HttpServletRequest ham = ham(istek);
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("cozulen_istemci", coz(istek));
        m.put("baglanti_adresi", ham.getRemoteAddr());
        m.put("baglanti_guvenilir_vekil", guvenilirVekil(ham.getRemoteAddr()));
        m.put("spring_adresi", istek.getRemoteAddr());
        m.put("vekil_sayisi", vekilSayisi);
        m.put("baslik_ayari", baslik);
        Map<String, String> basliklar = new LinkedHashMap<>();
        for (String ad : List.of("X-Forwarded-For", "X-Real-IP", "True-Client-IP", "CF-Connecting-IP", "Forwarded",
                "X-Forwarded-Proto", "X-Forwarded-Host", "CF-Ray", "Via")) {
            List<String> d = new ArrayList<>();
            ham.getHeaders(ad).asIterator().forEachRemaining(d::add);
            if (!d.isEmpty()) basliklar.put(ad, String.join(" | ", d));
        }
        m.put("basliklar", basliklar);
        return m;
    }

    static HttpServletRequest ham(HttpServletRequest istek) {
        ServletRequest r = istek;
        while (r instanceof ServletRequestWrapper w) r = w.getRequest();
        return r instanceof HttpServletRequest h ? h : istek;
    }

    static List<String> zincir(HttpServletRequest ham) {
        List<String> z = new ArrayList<>();
        ham.getHeaders("X-Forwarded-For").asIterator().forEachRemaining(satir -> {
            for (String p : satir.split(",")) if (!p.isBlank()) z.add(p.strip());
        });
        return z;
    }

    /** Yerel ve özel ağ adresleri (Render'ın iç ağı, yerel geliştirme ve testler). */
    static boolean guvenilirVekil(String adres) {
        try {
            if (adres == null || !adres.matches("[0-9a-fA-F:.]+")) return false;   // ad çözümlemesi yapılmasın
            InetAddress a = InetAddress.getByName(adres);
            return a.isLoopbackAddress() || a.isSiteLocalAddress() || a.isLinkLocalAddress()
                    || (a.getAddress().length == 16 && (a.getAddress()[0] & 0xfe) == 0xfc);  // IPv6 ULA fc00::/7
        } catch (Exception e) {
            return false;
        }
    }
}
