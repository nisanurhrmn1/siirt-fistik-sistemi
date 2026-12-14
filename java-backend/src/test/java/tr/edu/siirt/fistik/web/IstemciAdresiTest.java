package tr.edu.siirt.fistik.web;

import jakarta.servlet.http.HttpServletRequestWrapper;
import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockHttpServletRequest;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** IP deneme sınırları sahte X-Forwarded-For başlığıyla atlatılamamalı. */
class IstemciAdresiTest {

    private static MockHttpServletRequest istek(String baglanti, String... xff) {
        MockHttpServletRequest r = new MockHttpServletRequest();
        r.setRemoteAddr(baglanti);
        for (String x : xff) r.addHeader("X-Forwarded-For", x);
        return r;
    }

    private final IstemciAdresi birVekil = new IstemciAdresi(1, "");

    @Test
    void vekildenGelinceSagdakiGercekAdresAlinir() {
        // İstemci "1.1.1.1" yazdı, Render'ın vekili gerçek adresi (203.0.113.7) sona ekledi
        assertEquals("203.0.113.7", birVekil.coz(istek("10.20.30.40", "1.1.1.1, 203.0.113.7")));
        assertEquals("203.0.113.7", birVekil.coz(istek("10.20.30.40", "1.1.1.1", "203.0.113.7")));   // ayrı satırlar
        assertEquals("203.0.113.7", birVekil.coz(istek("10.20.30.40", "203.0.113.7")));
    }

    @Test
    void dogrudanBaglantidaBasligaHicBakilmaz() {
        // Vekil olmayan (genel) adresten gelen istek başlıkla kimlik değiştiremez
        assertEquals("198.51.100.9", birVekil.coz(istek("198.51.100.9", "1.1.1.1")));
        assertEquals("198.51.100.9", birVekil.coz(istek("198.51.100.9")));
    }

    @Test
    void baslikYoksaBaglantiAdresi() {
        assertEquals("10.0.0.5", birVekil.coz(istek("10.0.0.5")));
    }

    @Test
    void ikiVekilVeOzelBaslik() {
        IstemciAdresi iki = new IstemciAdresi(2, "");
        assertEquals("203.0.113.7", iki.coz(istek("10.0.0.1", "1.1.1.1, 203.0.113.7, 172.70.1.1")));
        assertEquals("203.0.113.7", iki.coz(istek("10.0.0.1", "203.0.113.7")));   // zincir kısaysa en soldaki
        IstemciAdresi baslikli = new IstemciAdresi(1, "True-Client-IP");
        MockHttpServletRequest r = istek("10.0.0.1", "1.1.1.1, 172.70.1.1");
        r.addHeader("True-Client-IP", "203.0.113.8");
        assertEquals("203.0.113.8", baslikli.coz(r));
        MockHttpServletRequest dogrudan = istek("198.51.100.9");
        dogrudan.addHeader("True-Client-IP", "1.1.1.1");
        assertEquals("198.51.100.9", baslikli.coz(dogrudan));          // vekil değilse özel başlık da yok sayılır
    }

    @Test
    void springinSarmaladigiIstekAltindakiHamBaglantiOkunur() {
        MockHttpServletRequest ham = istek("10.0.0.1", "1.1.1.1, 203.0.113.7");
        var sarili = new HttpServletRequestWrapper(ham) {
            @Override public String getRemoteAddr() { return "1.1.1.1"; }   // framework stratejisinin verdiği (sahte) değer
        };
        assertEquals("203.0.113.7", birVekil.coz(sarili));
    }

    @Test
    void guvenilirVekilAraliklari() {
        for (String a : new String[]{"127.0.0.1", "10.1.2.3", "172.16.0.1", "192.168.1.1", "::1", "fd00::1"})
            assertTrue(IstemciAdresi.guvenilirVekil(a), a);
        for (String a : new String[]{"8.8.8.8", "203.0.113.7", "2001:db8::1", "ornek.com", "", null})
            assertFalse(IstemciAdresi.guvenilirVekil(a), String.valueOf(a));
    }
}
