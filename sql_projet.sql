-- -------------------
-- Drop both tables --
-- -------------------

DROP TABLE IF EXISTS skis;

DROP TABLE IF EXISTS type_ski;


-- ---------------------
-- Create both tables --
-- ---------------------

CREATE TABLE type_ski
(
    id          INT AUTO_INCREMENT PRIMARY KEY,
    libelle_type VARCHAR(255)
);

CREATE TABLE skis
(
    id           INT AUTO_INCREMENT PRIMARY KEY,
    modele_ski    VARCHAR(255),
    date_achat    DATE,
    etat         VARCHAR(255),
    prix_achat    INT,
    prix_location INT,
    taille       INT,
    type_ski_id   INT,
    image_ski     VARCHAR(255),
    CONSTRAINT fk_ski_type_ski
        FOREIGN KEY (type_ski_id) REFERENCES type_ski (id)
);


-- --------------------------
-- Insert data in both tables
-- --------------------------

INSERT INTO type_ski (libelle_type)
VALUES ('Mini-ski'),
       ('Ski de fond'),
       ('Ski de piste'),
       ('Ski de randonnée'),
       ('Freestyle'),
       ('Freeride');

INSERT INTO skis (modele_ski, date_achat, etat, prix_achat, prix_location, taille, type_ski_id, image_ski)
VALUES ('Wedze 500', '2019-05-20', 'Très Bon', 240, 50, 172, 5, 'wedze_500.jpg'),
       ('Wedze 500 Slash 100', '2020-09-13', 'Neuf', 360, 75, 184, 6, 'wedze_500_slash_100.jpg'),
       ('Inovix XC S 500', '2019-11-19', 'Assez Bon', 155, 30, 205, 2, 'inovix_xc_s_500.jpg'),
       ('Rossignol Experience 80', '2018-09-12', 'Très Bon', 380, 38, 174, 3, 'rossignol_experience_80.jpg'),
       ('Wedze Mountain touring MT85', '2018-07-11', 'Très Bon', 575, 56, 176, 4, 'wedze_mountain_touring_mt85.jpg'),
       ('Atomic Redster X5', '2019-05-20', 'Assez Bon', 370, 32, 177, 3, 'atomic_redster_x5.png'),
       ('Rossignol Experience 84', '2019-11-01', 'Bon', 540, 35, 184, 3, 'rossignol_experience_84.png'),
       ('Salomon Max 8S', '2017-02-11', 'Très Bon', 500, 50, 165, 3, 'salomon_max_8s.png'),
       ('Atomic Vantage 77 TI', '2019-05-20', 'Bon', 420, 41, 156, 3, 'atomic_vantage_77_ti.jpg'),
       ('Dynastar Vertical Deer', '2017-11-25', 'Mauvais', 697, 22, 180, 4, 'dynastar_vertical_deer.jpg'),
       ('Elan Ripstick 96', '2020-04-16', 'Très Bon', 490, 42, 181, 6, 'elan_ripstick_96.jpg'),
       ('Salomon Distance M10 GW L90', '2019-08-30', 'Neuf', 299, 34, 125, 1, 'salomon_distance_m10_gw_l90.jpg'),
       ('Rossignol Freeze Xpress GW', '2020-01-04', 'Très Bon', 269, 21, 118, 1, 'rossignol_freeze_xpress_gw.jpg');

-- ------------------------------------------------------
-- Suppression de la contrainte d'intégrité référentielle
-- ------------------------------------------------------

ALTER TABLE skis
    DROP FOREIGN KEY fk_ski_type_ski;

-- ------------------------------------------------
-- Ajout de la contrainte d'intégrité référentielle
-- ------------------------------------------------

ALTER TABLE skis
    ADD CONSTRAINT fk_ski_type_ski FOREIGN KEY (type_ski_id) REFERENCES type_ski (id);


-- ----------------------------------
-- Requête avec fonction d'agrégation
-- ----------------------------------

SELECT type_ski.id,
       libelle_type,
       SUM(prix_achat)    cout_stock,
       SUM(prix_location) cout_stock_location,
       COUNT(*)          nombre_skis
FROM type_ski
         LEFT JOIN skis ON skis.type_ski_id = type_ski.id
GROUP BY type_ski.id, libelle_type
ORDER BY libelle_type;


-- ----------------
-- Requête préparée
-- ----------------

PREPARE stmt1 FROM 'UPDATE skis SET etat = (?) WHERE id=(?)';
SET @etat = 'Neuf';
SET @id = 1;
EXECUTE stmt1 USING @etat, @id;
DEALLOCATE PREPARE stmt1;

SELECT * FROM skis;