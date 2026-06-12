## Setup

- Use pytest for tests
- Use .env for credential configuration
- Use uv for the python environment

## Schema

```sql
CREATE TABLE `daily_purchase_report` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `createdOnDate` date NOT NULL,
  `terminalId` varchar(36) DEFAULT NULL,
  `brandId` varchar(36) DEFAULT NULL,
  `type` varchar(16) NOT NULL,
  `status` varchar(32) NOT NULL DEFAULT 'created',
  `result` varchar(32) DEFAULT NULL,
  `paymentMethod` varchar(32) DEFAULT NULL,
  `transactionCountry` varchar(8) DEFAULT NULL,
  `flow` varchar(32) DEFAULT NULL,
  `totalTransactionCount` int NOT NULL DEFAULT '0',
  `totalAmount` decimal(16,2) NOT NULL DEFAULT '0.00',
  `totalBaseAmount` decimal(16,2) NOT NULL DEFAULT '0.00',
  `currency` varchar(8) DEFAULT NULL,
  `errorCode` varchar(128) DEFAULT NULL,
  `statusUpdatedAt` datetime(6) NOT NULL,
  `bin` varchar(8) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_date_type_status` (`createdOnDate`,`type`,`status`),
  KEY `idx_date_type_result` (`createdOnDate`,`type`,`result`),
  KEY `idx_date_type` (`createdOnDate`,`type`),
  KEY `FK_6b5125fd7564cdb77b3ea1bdc17` (`terminalId`),
  KEY `FK_64b6e7678b58834faf0c85f3508` (`brandId`),
  KEY `FK_7e336dfaeef1a10b15ba78be52d` (`bin`),
  KEY `FK_8bd7c3bf392c66aa27fd5b7c048` (`transactionCountry`),
  KEY `FK_554557da8ce8554eb933e111b9c` (`paymentMethod`),
  CONSTRAINT `FK_554557da8ce8554eb933e111b9c` FOREIGN KEY (`paymentMethod`) REFERENCES `payment_methods` (`code`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `FK_64b6e7678b58834faf0c85f3508` FOREIGN KEY (`brandId`) REFERENCES `spell_brand` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `FK_6b5125fd7564cdb77b3ea1bdc17` FOREIGN KEY (`terminalId`) REFERENCES `spell_terminals` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `FK_7e336dfaeef1a10b15ba78be52d` FOREIGN KEY (`bin`) REFERENCES `card_bins` (`bin`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `FK_8bd7c3bf392c66aa27fd5b7c048` FOREIGN KEY (`transactionCountry`) REFERENCES `countries` (`code`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=48827787 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- client_service.acquirer_account_fee_rules definition

CREATE TABLE `acquirer_account_fee_rules` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `acquirerAccountId` int NOT NULL,
  `startsOn` date NOT NULL DEFAULT '1970-01-01',
  `feeType` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `feeSource` enum('local','apicall') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT 'local',
  `rollingReserveReturnDays` int NOT NULL DEFAULT '180',
  `rollingReservePercent` decimal(10,2) NOT NULL DEFAULT '0.00',
  `rollingReserveCapValue` decimal(10,2) DEFAULT NULL,
  `rollingReserveFormulaType` enum('classic','without_total_fee') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT 'classic',
  `processingFeePercentEU` decimal(10,2) NOT NULL DEFAULT '0.00',
  `processingFeePercentNonEU` decimal(10,2) NOT NULL DEFAULT '0.00',
  `conversionFeePercent` decimal(10,2) NOT NULL DEFAULT '0.00',
  `chargebackFeeFixed` decimal(10,2) NOT NULL DEFAULT '0.00',
  `refundFeeFixed` decimal(10,2) NOT NULL DEFAULT '0.00',
  `refundFeePercent` decimal(10,2) NOT NULL DEFAULT '0.00',
  `declinedFeeFixed` decimal(10,2) NOT NULL DEFAULT '0.00',
  `successFeeFixedEU` decimal(10,2) NOT NULL DEFAULT '0.00',
  `successFeeFixedNonEU` decimal(10,2) NOT NULL DEFAULT '0.00',
  `agentFeePercent` decimal(10,2) NOT NULL DEFAULT '0.00',
  `settlementFeeFixed` decimal(10,2) NOT NULL DEFAULT '0.00',
  `settlementFeePercent` decimal(10,2) NOT NULL DEFAULT '0.00',
  `bankFeePercent` decimal(10,2) NOT NULL DEFAULT '0.00',
  `agentFeeType` enum('volume','gross_profit') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT 'volume',
  `fixedFeeCurrency` varchar(8) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT 'EUR',
  `createdAt` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updatedAt` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`) USING BTREE,
  KEY `IDX_AFR_ACCOUNT_ID` (`acquirerAccountId`) USING BTREE,
  CONSTRAINT `FK_AFR_ACCOUNT` FOREIGN KEY (`acquirerAccountId`) REFERENCES `acquirer_accounts` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB AUTO_INCREMENT=138 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- client_service.spell_purchase_success_rate definition

CREATE TABLE `spell_purchase_success_rate` (
  `id` varchar(36) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `Date` date NOT NULL,
  `Country` varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `Acquirer` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `Bin` varchar(8) DEFAULT NULL,
  `cardIssuer` varchar(255) DEFAULT NULL,
  `companyId` varchar(36) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `companyName` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `brandId` varchar(36) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `brandName` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `terminalUid` varchar(36) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `terminalName` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `paymentMethod` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL,
  `totalTransactionCount` int NOT NULL DEFAULT '0',
  `successfullTransactionCount` int NOT NULL DEFAULT '0',
  `unsuccessfulTransactionCount` int NOT NULL DEFAULT '0',
  `successfullCardCount` int NOT NULL DEFAULT '0',
  `failedCardCount` int NOT NULL DEFAULT '0',
  `Rate` decimal(16,4) DEFAULT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  KEY `IDX_fe75ed40a0bd33c75f5911d4b4` (`Date`) USING BTREE,
  KEY `IDX_bba9f7c30b900506e58686fe1a` (`Country`) USING BTREE,
  KEY `IDX_de11e5680e486e8efb7f6e46d8` (`Acquirer`) USING BTREE,
  KEY `IDX_24f3508b254db4664ebe1e23b9` (`companyId`) USING BTREE,
  KEY `IDX_78556102ca6b5e1d5dd8ae2d26` (`companyName`) USING BTREE,
  KEY `IDX_de1cef8a2bc319b109f21f2cbc` (`brandId`) USING BTREE,
  KEY `IDX_2b67131c39b5d8f7ddaacdaae8` (`brandName`) USING BTREE,
  KEY `IDX_eebc22210ce43f71b838c1d134` (`terminalUid`) USING BTREE,
  KEY `IDX_4a78f7aa59cc7e80e5d73ac4ed` (`terminalName`) USING BTREE,
  KEY `IDX_7efedba4d450d2e4bc667b1c2b` (`paymentMethod`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC;
```

### Google Query Hints

- Each table contains two additional columns, _dlt_load_id and _dlt_id
- Google query converts column names from camelCase to underscore_case
- Type DATETIME in mysql is should be TIMESTAMP
- Dates in BigQuery have the timestamp component "+00:00", but it's not present in mysql
