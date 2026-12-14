package tr.edu.siirt.fistik.kural;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** Kayan pencerede olay sayacı (bellekte; tek sunucu için yeterli). Anahtar başına son {@code pencere} içindeki olayları sayar. */
public class PencereSayaci {
    private final Duration pencere;
    private final Map<String, Deque<Instant>> kayitlar = new ConcurrentHashMap<>();

    public PencereSayaci(Duration pencere) {
        this.pencere = pencere;
    }

    public int say(String anahtar) {
        Deque<Instant> d = kayitlar.get(anahtar);
        if (d == null) return 0;
        synchronized (d) {
            Instant sinir = Instant.now().minus(pencere);
            while (!d.isEmpty() && d.peekFirst().isBefore(sinir)) d.pollFirst();
            return d.size();
        }
    }

    public void ekle(String anahtar) {
        Deque<Instant> d = kayitlar.computeIfAbsent(anahtar, k -> new ArrayDeque<>());
        synchronized (d) {
            d.addLast(Instant.now());
        }
        // Bellek şişmesin: eski ve boşalmış anahtarlar arada bir temizlenir
        if (kayitlar.size() > 10_000) kayitlar.keySet().removeIf(k -> say(k) == 0);
    }

    public void sifirla(String anahtar) {
        kayitlar.remove(anahtar);
    }

    public Duration pencere() {
        return pencere;
    }
}
