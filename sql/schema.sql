CREATE DATABASE IF NOT EXISTS f1_project
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_bin;

USE f1_project;

SET NAMES utf8mb4;

CREATE TABLE `Drivers` (
  `driver_id` INT NOT NULL,
  `source_api_id` VARCHAR(100) NOT NULL,
  `driver_ref` VARCHAR(100),
  `given_name` VARCHAR(100) NOT NULL,
  `family_name` VARCHAR(100) NOT NULL,
  `nationality` VARCHAR(100),
  `date_of_birth` DATE,
  PRIMARY KEY (driver_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE `Constructors` (
  `constructor_id` INT NOT NULL,
  `source_api_id` VARCHAR(100) NOT NULL,
  `constructor_ref` VARCHAR(100),
  `name` VARCHAR(200) NOT NULL,
  `nationality` VARCHAR(100),
  PRIMARY KEY (constructor_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE `Circuits` (
  `circuit_id` INT NOT NULL,
  `source_api_id` VARCHAR(100) NOT NULL,
  `circuit_ref` VARCHAR(100),
  `name` VARCHAR(200) NOT NULL,
  `locality` VARCHAR(100),
  `country` VARCHAR(100),
  `latitude` DECIMAL(12,8),
  `longitude` DECIMAL(12,8),
  PRIMARY KEY (circuit_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE `Races` (
  `race_id` INT NOT NULL,
  `source_session_id` INT NOT NULL,
  `season` INT NOT NULL,
  `round_number` INT NOT NULL,
  `race_name` VARCHAR(200) NOT NULL,
  `race_date` DATE NOT NULL,
  `circuit_id` INT NOT NULL,
  PRIMARY KEY (race_id),
  UNIQUE (season, round_number),
  UNIQUE (source_session_id),
  FOREIGN KEY (circuit_id) REFERENCES Circuits(circuit_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE `Results` (
  `race_id` INT NOT NULL,
  `driver_id` INT NOT NULL,
  `constructor_id` INT NOT NULL,
  `source_session_entry_id` INT NOT NULL,
  `grid_position` INT,
  `result_order` INT,
  `points` DECIMAL(8,3),
  `laps_completed` INT,
  `status_code` INT,
  `status_text` VARCHAR(200),
  `is_classified` TINYINT,
  `status_category` VARCHAR(40),
  `is_finisher` TINYINT,
  `eligible_position_gain` TINYINT,
  `observed_lap_count` INT,
  `missing_recorded_lap_count` INT,
  `extra_recorded_lap_count` INT,
  PRIMARY KEY (race_id, driver_id),
  UNIQUE (source_session_entry_id),
  FOREIGN KEY (race_id) REFERENCES Races(race_id),
  FOREIGN KEY (driver_id) REFERENCES Drivers(driver_id),
  FOREIGN KEY (constructor_id) REFERENCES Constructors(constructor_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE `LapTimes` (
  `race_id` INT NOT NULL,
  `driver_id` INT NOT NULL,
  `lap_number` INT NOT NULL,
  `source_lap_id` INT NOT NULL,
  `position` INT,
  `lap_time_ms` INT NOT NULL,
  `is_deleted` TINYINT,
  `beyond_official_lap_count` TINYINT,
  `race_time_outlier` TINYINT,
  PRIMARY KEY (race_id, driver_id, lap_number),
  UNIQUE (source_lap_id),
  FOREIGN KEY (race_id, driver_id) REFERENCES Results(race_id, driver_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;