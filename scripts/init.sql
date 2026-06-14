-- =============================================================
-- Robo-Advisor — initialisation PostgreSQL
-- Exécuté automatiquement par Docker au premier démarrage
-- =============================================================

-- Extensions utiles
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Vérification de la base
SELECT current_database(), current_user, version();
