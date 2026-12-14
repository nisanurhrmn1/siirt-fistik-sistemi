package tr.edu.siirt.fistik.api;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import tr.edu.siirt.fistik.web.IstemciAdresi;

import java.util.Map;

/** Yönetici tanı uçları. Yalnızca çağıranın kendi isteğine ait bilgi döner. */
@RestController
@RequestMapping("/api/v1/yonetim")
@PreAuthorize(Yetki.KULLANICI)
@Tag(name = "Yönetim")
public class Tani {
    private final IstemciAdresi istemci;

    public Tani(IstemciAdresi istemci) {
        this.istemci = istemci;
    }

    @GetMapping("/istemci-adresi")
    @Operation(summary = "Deneme sınırlarının bu istek için gördüğü istemci adresi ve vekil başlıkları (yönetici)")
    public Map<String, Object> istemciAdresi(HttpServletRequest istek) {
        return istemci.tani(istek);
    }
}
