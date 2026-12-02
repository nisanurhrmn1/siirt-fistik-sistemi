package tr.edu.siirt.fistik;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import tr.edu.siirt.fistik.alan.TicketStatus;

import java.util.EnumSet;

import static org.junit.jupiter.api.Assertions.*;
import static tr.edu.siirt.fistik.alan.TicketStatus.*;

/**
 * Fiş durum makinesinin geçiş tablosu (docs/04_DURUM_MAKINELERI_VE_SOZLESMELER.md §2.2) koddakiyle aynı mı?
 * Belgedeki tabloyu değiştiren, bu testi de değiştirmek zorunda kalır.
 */
class DurumMakinesiTest {

    @ParameterizedTest(name = "{0} → {1}")
    @CsvSource({
            "GROSS_WEIGHED, NET_WEIGHED", "GROSS_WEIGHED, CANCELLED",
            "NET_WEIGHED, GRADED", "NET_WEIGHED, DEPOSITED", "NET_WEIGHED, CANCELLED",
            "GRADED, SETTLED", "GRADED, CANCELLED"})
    void izinliGecisler(TicketStatus kaynak, TicketStatus hedef) {
        assertTrue(kaynak.gecebilir(hedef));
    }

    @Test
    void tablodaOlmayanHerGecisYasak() {
        int izinli = 0;
        for (TicketStatus k : TicketStatus.values())
            for (TicketStatus h : TicketStatus.values())
                if (k.gecebilir(h)) izinli++;
        assertEquals(7, izinli, "Belgedeki tabloda tam 7 izinli geçiş var");
        for (TicketStatus s : TicketStatus.values()) assertFalse(s.gecebilir(s), s + " kendine geçmemeli");
    }

    @ParameterizedTest(name = "{0} son durumdur")
    @CsvSource({"SETTLED", "DEPOSITED", "CANCELLED"})
    void sonDurumlardanCikisYok(TicketStatus son) {
        assertTrue(son.sonDurum());
        assertTrue(son.sonrakiler().isEmpty());
        for (TicketStatus h : TicketStatus.values()) assertFalse(son.gecebilir(h), son + " → " + h);
    }

    @Test
    void geriyeGecisYok() {
        assertFalse(SETTLED.gecebilir(GRADED));          // fiyatı yeniden kilitlemek için geri dönülemez
        assertFalse(GRADED.gecebilir(NET_WEIGHED));
        assertFalse(NET_WEIGHED.gecebilir(GROSS_WEIGHED));
        assertFalse(DEPOSITED.gecebilir(GRADED));        // emanet bozdurma yeni bir fiş doğurur, emanet fişi durum değiştirmez
        assertFalse(GRADED.gecebilir(DEPOSITED));        // fiyatı kilitlenmiş fiş emanete dönemez
    }

    @Test
    void ancakHakedisiOlusmamisFisIptalEdilebilir() {
        assertEquals(EnumSet.of(GROSS_WEIGHED, NET_WEIGHED, GRADED),
                EnumSet.copyOf(java.util.Arrays.stream(TicketStatus.values()).filter(s -> s.gecebilir(CANCELLED)).toList()));
    }
}
