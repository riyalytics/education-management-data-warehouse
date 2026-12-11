-- =====================================================================
-- EMADW | Database and layered schemas
-- RAW -> STAGING -> CORE -> ANALYTICS -> REPORTING, plus AUDIT
-- =====================================================================
USE ROLE ACCOUNTADMIN;

CREATE DATABASE IF NOT EXISTS EDUCATION_DW_DEV
    COMMENT = 'Education Management & Analytics Data Warehouse';

USE DATABASE EDUCATION_DW_DEV;

CREATE SCHEMA IF NOT EXISTS RAW         COMMENT = 'Landing zone: 1:1 with source extracts';
CREATE SCHEMA IF NOT EXISTS STAGING     COMMENT = 'Typed, deduplicated, lightly cleaned';
CREATE SCHEMA IF NOT EXISTS CORE        COMMENT = 'Conformed dimensions and facts (star schema)';
CREATE SCHEMA IF NOT EXISTS ANALYTICS   COMMENT = 'Business marts, KPIs and derived metrics';
CREATE SCHEMA IF NOT EXISTS REPORTING   COMMENT = 'Power BI-facing views, wide and denormalised';
CREATE SCHEMA IF NOT EXISTS AUDIT       COMMENT = 'Load history, data quality and lineage';

SHOW SCHEMAS IN DATABASE EDUCATION_DW_DEV;
