package tr.edu.siirt.fistik.alan;

import java.util.EnumSet;
import java.util.Map;
import java.util.Set;

/**
 * Teslimat (kantar fişi) yaşam döngüsü — durum makinesi. Belge: docs/04_DURUM_MAKINELERI_VE_SOZLESMELER.md
 * <pre>
 *   (yeni) → GROSS_WEIGHED → NET_WEIGHED → GRADED → SETTLED
 *                                       ↘ DEPOSITED            (emanet: bozdurma yeni bir EB fişi doğurur)
 *   GROSS_WEIGHED / NET_WEIGHED / GRADED → CANCELLED           (hakedişi oluşmamış fiş)
 * </pre>
 * SETTLED, DEPOSITED ve CANCELLED son durumlardır: bu durumdan çıkış yoktur; düzeltme ters kayıtla yapılır.
 * Aynı tablo veritabanında da uygulanır (V11, {@code trg_weigh_tickets_status_transition}).
 */
public enum TicketStatus {
    GROSS_WEIGHED, NET_WEIGHED,
    /** Emanet: kalite sınıfı ve lot var, siloda duruyor; fiyat ve hakediş "satışa çevir" ile oluşur. */
    DEPOSITED,
    GRADED, SETTLED, CANCELLED;

    /** Tek adımlık izinli geçişler. Tabloda olmayan her geçiş bilinçli olarak yasaktır. */
    private static final Map<TicketStatus, Set<TicketStatus>> GECISLER = Map.of(
            GROSS_WEIGHED, EnumSet.of(NET_WEIGHED, CANCELLED),
            NET_WEIGHED, EnumSet.of(GRADED, DEPOSITED, CANCELLED),
            GRADED, EnumSet.of(SETTLED, CANCELLED),
            DEPOSITED, EnumSet.noneOf(TicketStatus.class),
            SETTLED, EnumSet.noneOf(TicketStatus.class),
            CANCELLED, EnumSet.noneOf(TicketStatus.class));

    public boolean gecebilir(TicketStatus hedef) {
        return GECISLER.get(this).contains(hedef);
    }

    public Set<TicketStatus> sonrakiler() {
        return EnumSet.copyOf(GECISLER.get(this));
    }

    /** Son durum: buradan hiçbir duruma geçilemez. */
    public boolean sonDurum() {
        return GECISLER.get(this).isEmpty();
    }
}
