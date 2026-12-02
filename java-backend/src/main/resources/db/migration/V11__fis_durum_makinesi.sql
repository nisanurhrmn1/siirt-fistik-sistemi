-- ════════════════════════════════════════════════════════════════════════
-- Fiş durum makinesi veritabanında da uygulanır (docs/04_DURUM_MAKINELERI_VE_SOZLESMELER.md).
-- Java tarafı tek adımlık geçişleri denetler (TicketStatus.gecebilir). Burada, Hibernate'in bir işlem içindeki
-- birkaç adımı tek UPDATE'te yazabilmesi nedeniyle, tablonun geçişli kapanışı (ileriye ulaşılabilen durumlar) kabul edilir.
-- Kesin kural: son durumlardan (SETTLED, DEPOSITED, CANCELLED) hiçbir duruma geçilemez; geriye gidilemez.
-- ════════════════════════════════════════════════════════════════════════
CREATE OR REPLACE FUNCTION fn_weigh_tickets_status_transition() RETURNS trigger AS $$
BEGIN
    IF NEW.status IS DISTINCT FROM OLD.status AND NOT (
           (OLD.status = 'GROSS_WEIGHED' AND NEW.status IN ('NET_WEIGHED', 'GRADED', 'DEPOSITED', 'SETTLED', 'CANCELLED'))
        OR (OLD.status = 'NET_WEIGHED'   AND NEW.status IN ('GRADED', 'DEPOSITED', 'SETTLED', 'CANCELLED'))
        OR (OLD.status = 'GRADED'        AND NEW.status IN ('SETTLED', 'CANCELLED'))) THEN
        RAISE EXCEPTION 'Geçersiz fiş durumu geçişi (fiş %): % → %', OLD.ticket_no, OLD.status, NEW.status;
    END IF;
    RETURN NEW;
END $$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_weigh_tickets_status_transition ON weigh_tickets;
CREATE TRIGGER trg_weigh_tickets_status_transition
    BEFORE UPDATE OF status ON weigh_tickets
    FOR EACH ROW EXECUTE FUNCTION fn_weigh_tickets_status_transition();
