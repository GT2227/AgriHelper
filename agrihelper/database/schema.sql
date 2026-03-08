-- ============================================================
--  AgriHelper  ·  Full MySQL Schema
--  Run: mysql -u root -p < database/schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS agrihelper CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE agrihelper;

-- ─── Roles ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS roles (
    id          TINYINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(30) NOT NULL UNIQUE,   -- learner | farmer | premium_farmer | buyer
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

INSERT IGNORE INTO roles (name) VALUES
    ('learner'), ('farmer'), ('premium_farmer'), ('buyer');

-- ─── Users ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(120) NOT NULL,
    email           VARCHAR(180) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    role_id         TINYINT UNSIGNED NOT NULL,
    phone           VARCHAR(20),
    location        VARCHAR(120),
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_users_role FOREIGN KEY (role_id) REFERENCES roles(id)
);

-- ─── Crop Knowledge (Learner) ────────────────────────────────
CREATE TABLE IF NOT EXISTS crops (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(100) NOT NULL,
    description     TEXT,
    growth_timeline VARCHAR(120),          -- e.g. "90-120 days"
    image_url       VARCHAR(255),
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS crop_varieties (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    crop_id     INT UNSIGNED NOT NULL,
    name        VARCHAR(100) NOT NULL,
    description TEXT,
    CONSTRAINT fk_variety_crop FOREIGN KEY (crop_id) REFERENCES crops(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS crop_soil_types (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    crop_id     INT UNSIGNED NOT NULL,
    soil_type   VARCHAR(80) NOT NULL,
    notes       TEXT,
    CONSTRAINT fk_soil_crop FOREIGN KEY (crop_id) REFERENCES crops(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS crop_inputs (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    crop_id     INT UNSIGNED NOT NULL,
    input_type  ENUM('manure','fertilizer','bio_pesticide','organic_pest_control') NOT NULL,
    name        VARCHAR(120) NOT NULL,
    dosage      VARCHAR(120),
    notes       TEXT,
    CONSTRAINT fk_input_crop FOREIGN KEY (crop_id) REFERENCES crops(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS crop_modules (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    crop_id     INT UNSIGNED NOT NULL,
    chapter_no  TINYINT UNSIGNED NOT NULL,
    title       VARCHAR(180) NOT NULL,
    content     LONGTEXT NOT NULL,
    CONSTRAINT fk_module_crop FOREIGN KEY (crop_id) REFERENCES crops(id) ON DELETE CASCADE
);

-- ─── Farmer Profile ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS farmer_profiles (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id         INT UNSIGNED NOT NULL UNIQUE,
    crop_name       VARCHAR(100) NOT NULL,
    crop_variety    VARCHAR(100),
    land_area_acres DECIMAL(8,2),
    sowing_date     DATE,
    expected_harvest_date DATE,
    notes           TEXT,
    CONSTRAINT fk_fp_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ─── Expenses ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS expense_categories (
    id      TINYINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name    VARCHAR(60) NOT NULL UNIQUE   -- seeds | fertilizer | pesticide | labour | irrigation | other
);

INSERT IGNORE INTO expense_categories (name) VALUES
    ('seeds'), ('fertilizer'), ('pesticide'), ('labour'), ('irrigation'), ('other');

CREATE TABLE IF NOT EXISTS expenses (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    farmer_id       INT UNSIGNED NOT NULL,   -- references users.id
    category_id     TINYINT UNSIGNED NOT NULL,
    item_name       VARCHAR(180) NOT NULL,
    quantity        DECIMAL(10,2),
    unit            VARCHAR(30),
    unit_price      DECIMAL(10,2) NOT NULL,
    total_amount    DECIMAL(12,2) GENERATED ALWAYS AS (quantity * unit_price) STORED,
    purchase_date   DATE NOT NULL,
    notes           TEXT,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_exp_farmer   FOREIGN KEY (farmer_id)   REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_exp_category FOREIGN KEY (category_id) REFERENCES expense_categories(id)
);

-- ─── Expected Returns ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS expected_returns (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    farmer_id       INT UNSIGNED NOT NULL UNIQUE,
    expected_yield_kg DECIMAL(10,2),
    expected_price_per_kg DECIMAL(8,2),
    actual_yield_kg DECIMAL(10,2),
    actual_price_per_kg DECIMAL(8,2),
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_er_farmer FOREIGN KEY (farmer_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ─── Buyer Listings ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS buyer_listings (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    buyer_id        INT UNSIGNED NOT NULL,
    crop_name       VARCHAR(100) NOT NULL,
    variety         VARCHAR(100),
    quantity_kg     DECIMAL(10,2) NOT NULL,
    max_price_per_kg DECIMAL(8,2),
    location        VARCHAR(120),
    quality_notes   TEXT,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_bl_buyer FOREIGN KEY (buyer_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ─── Messages ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS messages (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    sender_id   INT UNSIGNED NOT NULL,
    receiver_id INT UNSIGNED NOT NULL,
    subject     VARCHAR(200),
    body        TEXT NOT NULL,
    is_read     BOOLEAN DEFAULT FALSE,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_msg_sender   FOREIGN KEY (sender_id)   REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_msg_receiver FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ─── Sensor Readings (Premium Farmer) ────────────────────────
CREATE TABLE IF NOT EXISTS sensor_readings (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    farmer_id       INT UNSIGNED NOT NULL,
    sensor_id       VARCHAR(80) NOT NULL,
    moisture_pct    DECIMAL(5,2) NOT NULL,
    temperature_c   DECIMAL(5,2),
    recorded_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_sr_farmer_time (farmer_id, recorded_at),
    CONSTRAINT fk_sr_farmer FOREIGN KEY (farmer_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ─── Alerts ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS alerts (
    id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    farmer_id   INT UNSIGNED NOT NULL,
    alert_type  ENUM('low_moisture','high_moisture','info') NOT NULL,
    message     TEXT NOT NULL,
    is_read     BOOLEAN DEFAULT FALSE,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_alert_farmer FOREIGN KEY (farmer_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ─── Seed Crop Data ──────────────────────────────────────────
INSERT IGNORE INTO crops (name, description, growth_timeline, image_url) VALUES
('Rice',     'Staple cereal grain grown in flooded paddies.',       '90-150 days',  NULL),
('Wheat',    'Cool-season cereal, major food staple worldwide.',    '100-130 days', NULL),
('Tomato',   'Warm-season fruit crop, high commercial value.',      '60-85 days',   NULL),
('Cotton',   'Fiber crop requiring long warm growing season.',      '150-180 days', NULL),
('Maize',    'Versatile cereal used for food, feed and industry.',  '90-120 days',  NULL);

-- Rice modules
INSERT IGNORE INTO crop_modules (crop_id, chapter_no, title, content) VALUES
(1, 1, 'Introduction to Rice Farming',
 'Rice (Oryza sativa) is one of the world\'s most important food crops, feeding more than half of the global population. It thrives in warm, humid climates with abundant water. Understanding the crop\'s basic biology — germination, tillering, panicle initiation, flowering, and grain filling — is the foundation of successful cultivation.'),
(1, 2, 'Land Preparation & Nursery',
 'Puddle the field to 15-20 cm depth. Maintain 5 cm standing water. Prepare nursery beds of 1 m width; broadcast pre-germinated seed at 40 g/m². Transplant 21-25 day seedlings at 2-3 per hill, 20×15 cm spacing.'),
(1, 3, 'Water Management',
 'Maintain 5 cm flood until two weeks before harvest. Alternate wetting and drying (AWD) can reduce water use by 30% without yield loss. Drain field 10-14 days before harvest to facilitate mechanised cutting.'),
(1, 4, 'Pest & Disease Management',
 'Key pests: stem borer, leaf folder, brown planthopper (BPH). Use resistant varieties, light traps, and Trichogramma egg parasitoids. For BPH apply neem-based biopesticides. Key diseases: blast, sheath blight — manage through balanced fertilisation and fungicide spray at heading.');

-- Wheat modules
INSERT IGNORE INTO crop_modules (crop_id, chapter_no, title, content) VALUES
(2, 1, 'Introduction to Wheat',
 'Wheat (Triticum aestivum) is a cool-season annual grown during the rabi (winter) season in South Asia. Optimal germination temperature is 20-25°C. The crop passes through germination, tillering, jointing, heading, and grain-fill stages over ~120 days.'),
(2, 2, 'Sowing & Crop Establishment',
 'Timely sowing (Nov 1-15 in North India) is critical. Seed rate 100 kg/ha for normal sowing. Seed treatment with Carboxin + Thiram 2 g/kg protects against loose smut and karnal bunt. Row spacing 22.5 cm.'),
(2, 3, 'Nutrient Management',
 'Apply NPK at 120:60:40 kg/ha. Split nitrogen: 50% basal, 25% at crown root initiation (CRI), 25% at heading. Zinc sulphate 25 kg/ha if deficient. Irrigate at CRI, tillering, jointing, flowering, and dough stages.');

-- Crop inputs
INSERT IGNORE INTO crop_inputs (crop_id, input_type, name, dosage, notes) VALUES
(1,'manure',      'Farm Yard Manure (FYM)',       '10 t/ha',   'Incorporate 2-3 weeks before transplanting'),
(1,'fertilizer',  'Urea',                         '130 kg/ha', 'Split application: 50% basal, 50% top-dress at tillering'),
(1,'bio_pesticide','Trichoderma viride',           '2.5 kg/ha', 'Soil application for root rot control'),
(1,'organic_pest_control','Neem Seed Kernel Extract','5% NSKE','Spray at BPH and stem borer infestation'),
(2,'manure',      'Farm Yard Manure (FYM)',       '6 t/ha',    'Incorporate before last ploughing'),
(2,'fertilizer',  'DAP',                          '130 kg/ha', 'Basal application at sowing'),
(2,'bio_pesticide','Pseudomonas fluorescens',     '2.5 kg/ha', 'Seed treatment or soil drench for root disease'),
(3,'manure',      'Vermicompost',                 '4 t/ha',    'Mix into planting pits'),
(3,'fertilizer',  'NPK 19:19:19',                 '3 kg/100L', 'Fertigation every 10 days'),
(3,'organic_pest_control','Yellow Sticky Traps',  '20/acre',   'Control whitefly and thrips');

-- Soil types
INSERT IGNORE INTO crop_soil_types (crop_id, soil_type, notes) VALUES
(1,'Clay loam',       'Ideal for water retention in paddy fields'),
(1,'Silty clay',      'Good nutrient holding capacity'),
(2,'Loam',            'Well-drained, fertile — best for wheat'),
(2,'Sandy loam',      'Needs more frequent irrigation'),
(3,'Well-drained loam','pH 6.0-7.0 ideal for tomatoes'),
(4,'Black cotton soil','Retains moisture; suits cotton well'),
(5,'Loam / Sandy loam','Good drainage critical; pH 5.8-7.0');

-- Crop varieties
INSERT IGNORE INTO crop_varieties (crop_id, name, description) VALUES
(1,'IR-64',     'High-yielding, semi-dwarf, 110-day duration'),
(1,'Sona Masuri','Medium-slender grain, popular in South India'),
(1,'Basmati 370','Aromatic long grain, premium export quality'),
(2,'HD-2967',   'Most widely grown wheat variety in India'),
(2,'PBW-343',   'Short-duration, rust-tolerant Punjab variety'),
(3,'Pusa Ruby',  'Indeterminate, good for fresh market'),
(3,'Arka Vikas', 'Determinate, suited for processing'),
(4,'Bt Cotton',  'Bollworm-resistant transgenic variety'),
(5,'NK-6240',    'High-yielding hybrid maize, 95-day duration');
