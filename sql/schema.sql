-- Schéma relationnel : l'activité de l'atelier (clients, devis, historique).
-- Relançable : rien n'est supprimé si les tables existent déjà.

CREATE TABLE IF NOT EXISTS client (
    id     SERIAL PRIMARY KEY,
    nom    TEXT NOT NULL,
    ville  TEXT,
    email  TEXT NOT NULL,
    UNIQUE (nom, email)
);

-- Devis produits par l'assistant, validés par Bruno.
CREATE TABLE IF NOT EXISTS devis (
    id              SERIAL PRIMARY KEY,
    numero          TEXT NOT NULL UNIQUE,
    client_id       INTEGER NOT NULL REFERENCES client (id),
    date_devis      DATE NOT NULL DEFAULT CURRENT_DATE,
    statut          TEXT NOT NULL DEFAULT 'envoye',
    notes           TEXT,
    majoration_pct  NUMERIC(5, 2) NOT NULL,
    total_ht        NUMERIC(12, 2) NOT NULL,
    total_tva       NUMERIC(12, 2) NOT NULL,
    total_ttc       NUMERIC(12, 2) NOT NULL
);

CREATE TABLE IF NOT EXISTS ligne_devis (
    id                SERIAL PRIMARY KEY,
    devis_id          INTEGER NOT NULL REFERENCES devis (id) ON DELETE CASCADE,
    position          INTEGER NOT NULL,
    ref_produit       TEXT,                     -- référence du graphe, vide si hors catalogue
    description       TEXT NOT NULL,
    quantite          NUMERIC(10, 2) NOT NULL CHECK (quantite > 0),
    prix_unitaire_ht  NUMERIC(12, 2) NOT NULL,
    temps_pose        NUMERIC(6, 2) NOT NULL,   -- heures par unité
    taux_horaire      NUMERIC(8, 2) NOT NULL,
    fourniture_ht     NUMERIC(12, 2) NOT NULL,
    pose_ht           NUMERIC(12, 2) NOT NULL,
    taux_tva          NUMERIC(4, 1) NOT NULL,
    regle_code        TEXT,                     -- règle de TVA du graphe, vide si TVA saisie à la main
    UNIQUE (devis_id, position)
);

-- Suivi Excel de Bruno, nettoyé. Rechargé entièrement à chaque passage du loader.
CREATE TABLE IF NOT EXISTS devis_historique (
    ligne_excel   INTEGER PRIMARY KEY,          -- pour retrouver la ligne d'origine
    numero        TEXT NOT NULL,
    date_devis    DATE,
    client        TEXT NOT NULL,
    ville         TEXT,
    objet         TEXT,
    montant       NUMERIC(12, 2),
    taux_tva      NUMERIC(4, 1),
    statut        TEXT NOT NULL CHECK (statut IN
                    ('signe', 'envoye', 'relance', 'en_attente', 'perdu', 'a_refaire', 'inconnu')),
    statut_brut   TEXT,                         -- valeur saisie par Bruno
    relance       BOOLEAN NOT NULL,
    remarque      TEXT,
    est_doublon   BOOLEAN NOT NULL
);
