package tr.edu.siirt.fistik.api;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

/** Excel'de açılan gün sonu raporu: kullanıcı girdisi formül olarak çalışmamalı (CSV/formül enjeksiyonu). */
class CsvRaporuTest {

    @Test
    void formulBaslangicliMetinEtkisizlesir() {
        assertEquals("'=HYPERLINK(\"\"http://x\"\")", CsvRaporu.alan("=HYPERLINK(\"http://x\")").replaceAll("^\"|\"$", ""));
        assertEquals("'+90 532", CsvRaporu.alan("+90 532"));
        assertEquals("'@SUM(A1)", CsvRaporu.alan("@SUM(A1)"));
        assertEquals("'-Ali", CsvRaporu.alan("-Ali"));
        assertEquals("'\tx", CsvRaporu.alan("\tx"));
    }

    @Test
    void sayilarVeOlagandisiOlmayanMetinDegismez() {
        assertEquals("-12,50", CsvRaporu.alan("-12,50"));
        assertEquals("1250", CsvRaporu.alan("1250"));
        assertEquals("Ahmet Yılmaz", CsvRaporu.alan("Ahmet Yılmaz"));
        assertEquals("", CsvRaporu.alan(null));
        assertEquals("\"a;b\"", CsvRaporu.alan("a;b"));
    }
}
