CREATE OR REPLACE FUNCTION fn_validar_aforo_venta()
RETURNS TRIGGER AS $$
DECLARE
    v_cupo_disponible INT;
    v_precio_unitario NUMERIC(10,2);
BEGIN
    -- Bloqueo a nivel de fila para evitar condiciones de carrera
    SELECT (cupo_total - cupo_vendido), precio
      INTO v_cupo_disponible, v_precio_unitario
      FROM tipos_boleta
     WHERE id_tipo_boleta = NEW.id_tipo_boleta
       FOR UPDATE;

    IF v_cupo_disponible IS NULL THEN
        RAISE EXCEPTION 'Tipo de boleta % no existe.', NEW.id_tipo_boleta;
    END IF;

    IF NEW.cantidad > v_cupo_disponible THEN
        RAISE EXCEPTION
            'Sin cupo suficiente. Disponibles: %, solicitadas: %.',
            v_cupo_disponible, NEW.cantidad;
    END IF;

    -- Calcular total si no viene informado
    IF NEW.total_pagado = 0 THEN
        NEW.total_pagado := v_precio_unitario * NEW.cantidad;
    END IF;

    -- Descontar cupo
    UPDATE tipos_boleta
       SET cupo_vendido = cupo_vendido + NEW.cantidad
     WHERE id_tipo_boleta = NEW.id_tipo_boleta;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_validar_aforo_venta
BEFORE INSERT ON ventas
FOR EACH ROW EXECUTE FUNCTION fn_validar_aforo_venta();




CREATE OR REPLACE FUNCTION fn_auditoria_presentaciones()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.inicio IS DISTINCT FROM NEW.inicio THEN
        INSERT INTO auditoria_presentaciones
            (id_presentacion, campo_modificado, valor_anterior, valor_nuevo)
        VALUES (OLD.id_presentacion, 'inicio',
                OLD.inicio::TEXT, NEW.inicio::TEXT);
    END IF;

    IF OLD.fin IS DISTINCT FROM NEW.fin THEN
        INSERT INTO auditoria_presentaciones
            (id_presentacion, campo_modificado, valor_anterior, valor_nuevo)
        VALUES (OLD.id_presentacion, 'fin',
                OLD.fin::TEXT, NEW.fin::TEXT);
    END IF;

    IF OLD.estado IS DISTINCT FROM NEW.estado THEN
        INSERT INTO auditoria_presentaciones
            (id_presentacion, campo_modificado, valor_anterior, valor_nuevo)
        VALUES (OLD.id_presentacion, 'estado',
                OLD.estado, NEW.estado);
    END IF;

    IF OLD.id_escenario IS DISTINCT FROM NEW.id_escenario THEN
        INSERT INTO auditoria_presentaciones
            (id_presentacion, campo_modificado, valor_anterior, valor_nuevo)
        VALUES (OLD.id_presentacion, 'id_escenario',
                OLD.id_escenario::TEXT, NEW.id_escenario::TEXT);
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_auditoria_presentaciones
AFTER UPDATE ON presentaciones
FOR EACH ROW EXECUTE FUNCTION fn_auditoria_presentaciones();

