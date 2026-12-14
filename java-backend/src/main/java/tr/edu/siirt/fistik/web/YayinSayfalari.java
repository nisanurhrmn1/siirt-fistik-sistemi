package tr.edu.siirt.fistik.web;

import org.springframework.core.io.ClassPathResource;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ResponseBody;

import java.io.IOException;
import java.nio.charset.StandardCharsets;

/**
 * Herkese açık sayfalar (Python sürümündeki app/web.py ile aynı adresler).
 * <ul>
 *   <li>{@code /} — tanıtım sayfası (static/index.html, Spring Boot karşılama sayfası)</li>
 *   <li>{@code /panel} — yönetim paneli (static/panel.html)</li>
 *   <li>{@code /gizlilik}, {@code /kullanim-kosullari} — KVKK aydınlatma metni ve kullanım koşulları</li>
 *   <li>{@code /llms.txt} — Türkçe içerik: karakter seti açıkça UTF-8 bildirilir</li>
 * </ul>
 * Dosyalar scripts/java_panel_aktar.py ile app/templates'ten üretilir.
 */
@Controller
public class YayinSayfalari {

    private static final MediaType METIN_UTF8 = new MediaType(MediaType.TEXT_PLAIN, StandardCharsets.UTF_8);

    @GetMapping("/panel")
    public String panel() {
        return "forward:/panel.html";
    }

    @GetMapping("/gizlilik")
    public String gizlilik() {
        return "forward:/gizlilik.html";
    }

    @GetMapping("/kullanim-kosullari")
    public String kullanimKosullari() {
        return "forward:/kullanim-kosullari.html";
    }

    @GetMapping("/llms.txt")
    @ResponseBody
    public ResponseEntity<String> llms() throws IOException {
        String metin = new ClassPathResource("static/llms.txt").getContentAsString(StandardCharsets.UTF_8);
        return ResponseEntity.ok().contentType(METIN_UTF8).body(metin);
    }
}
