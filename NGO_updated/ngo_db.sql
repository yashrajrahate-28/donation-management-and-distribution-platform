-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: ngo_db
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `assignment_otps`
--

DROP TABLE IF EXISTS `assignment_otps`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `assignment_otps` (
  `id` int NOT NULL AUTO_INCREMENT,
  `assignment_id` int NOT NULL,
  `purpose` varchar(20) NOT NULL,
  `recipient_email` varchar(255) NOT NULL,
  `otp_code` varchar(10) NOT NULL,
  `expires_at` datetime NOT NULL,
  `verified` tinyint(1) DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_assignment_purpose` (`assignment_id`,`purpose`),
  CONSTRAINT `assignment_otps_ibfk_1` FOREIGN KEY (`assignment_id`) REFERENCES `volunteer_assignments` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=71 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `assignment_otps`
--

LOCK TABLES `assignment_otps` WRITE;
/*!40000 ALTER TABLE `assignment_otps` DISABLE KEYS */;
INSERT INTO `assignment_otps` VALUES (1,9,'pickup','vyom01@gmail.com','076951','2025-10-31 07:34:42',0,'2025-10-31 07:24:41'),(2,9,'pickup','vyom01@gmail.com','966507','2025-10-31 07:36:06',0,'2025-10-31 07:26:06'),(3,13,'pickup','vyom01@gmail.com','864741','2025-10-31 07:40:34',0,'2025-10-31 07:30:34'),(4,13,'pickup','vyom01@gmail.com','649925','2025-10-31 07:44:16',0,'2025-10-31 07:34:16'),(5,13,'pickup','vyom01@gmail.com','094603','2025-10-31 07:44:20',0,'2025-10-31 07:34:19'),(6,10,'pickup','vyom01@gmail.com','823448','2025-10-31 07:44:21',0,'2025-10-31 07:34:21'),(7,13,'pickup','vyom01@gmail.com','494049','2025-10-31 07:44:22',0,'2025-10-31 07:34:21'),(8,13,'pickup','vyom01@gmail.com','134596','2025-10-31 07:44:26',0,'2025-10-31 07:34:26'),(9,13,'pickup','vyom01@gmail.com','817214','2025-10-31 07:44:27',0,'2025-10-31 07:34:26'),(10,13,'pickup','vyom01@gmail.com','264242','2025-10-31 07:44:27',0,'2025-10-31 07:34:26'),(11,13,'pickup','vyom01@gmail.com','005976','2025-10-31 07:44:53',0,'2025-10-31 07:34:53'),(12,13,'pickup','vyom01@gmail.com','078603','2025-10-31 07:44:54',0,'2025-10-31 07:34:53'),(13,13,'pickup','vyom01@gmail.com','494043','2025-10-31 07:44:54',0,'2025-10-31 07:34:53'),(14,13,'pickup','vyom01@gmail.com','463122','2025-10-31 07:44:54',0,'2025-10-31 07:34:54'),(15,13,'pickup','vyom01@gmail.com','590903','2025-10-31 07:44:54',0,'2025-10-31 07:34:54'),(16,13,'pickup','vyom01@gmail.com','218814','2025-10-31 07:44:54',0,'2025-10-31 07:34:54'),(17,13,'pickup','vyom01@gmail.com','297010','2025-10-31 07:47:51',0,'2025-10-31 07:37:50'),(18,10,'pickup','vyom01@gmail.com','156977','2025-10-31 07:47:54',0,'2025-10-31 07:37:53'),(19,9,'pickup','vyom01@gmail.com','857002','2025-10-31 07:48:10',0,'2025-10-31 07:38:10'),(20,13,'pickup','vyom01@gmail.com','332855','2025-10-31 07:55:02',0,'2025-10-31 07:45:02'),(21,13,'pickup','vyom01@gmail.com','553010','2025-10-31 07:58:49',0,'2025-10-31 07:48:49'),(22,9,'pickup','vyom01@gmail.com','709061','2025-10-31 08:00:56',0,'2025-10-31 07:50:55'),(23,13,'pickup','vyom01@gmail.com','027508','2025-10-31 08:01:09',0,'2025-10-31 07:51:09'),(24,13,'pickup','vyom01@gmail.com','055845','2025-10-31 08:13:08',0,'2025-10-31 08:03:08'),(25,13,'pickup','vyom01@gmail.com','745229','2025-10-31 08:16:50',0,'2025-10-31 08:06:49'),(26,10,'pickup','vyom01@gmail.com','041662','2025-10-31 08:16:59',0,'2025-10-31 08:06:59'),(27,13,'pickup','vyom01@gmail.com','799010','2025-10-31 08:19:31',0,'2025-10-31 08:09:30'),(28,13,'pickup','vyom01@gmail.com','571834','2025-10-31 08:21:19',1,'2025-10-31 08:11:18'),(29,9,'pickup','vyom01@gmail.com','901869','2025-10-31 08:22:23',1,'2025-10-31 08:12:23'),(30,9,'delivery','parampara37@gmail.com','339093','2025-10-31 08:26:54',0,'2025-10-31 08:16:53'),(31,15,'pickup','vyom01@gmail.com','751817','2025-10-31 08:30:43',1,'2025-10-31 08:20:43'),(32,15,'delivery','parampara37@gmail.com','905002','2025-10-31 08:31:11',0,'2025-10-31 08:21:10'),(33,15,'delivery','parampara37@gmail.com','804843','2025-10-31 08:37:41',0,'2025-10-31 08:27:41'),(34,9,'delivery','parampara37@gmail.com','525342','2025-10-31 08:39:46',0,'2025-10-31 08:29:46'),(35,15,'pickup','vyom01@gmail.com','810269','2025-10-31 08:41:29',0,'2025-10-31 08:31:29'),(36,15,'pickup','vyom01@gmail.com','414978','2025-10-31 08:42:02',0,'2025-10-31 08:32:02'),(37,15,'pickup','vyom01@gmail.com','775887','2025-10-31 08:56:56',1,'2025-10-31 08:46:56'),(38,13,'pickup','vyom01@gmail.com','480352','2025-10-31 08:58:13',0,'2025-10-31 08:48:12'),(39,13,'pickup','vyom01@gmail.com','141968','2025-10-31 08:59:26',0,'2025-10-31 08:49:25'),(40,13,'pickup','vyom01@gmail.com','602658','2025-10-31 08:59:43',0,'2025-10-31 08:49:42'),(41,13,'pickup','vyom01@gmail.com','855369','2025-10-31 09:04:30',1,'2025-10-31 08:54:29'),(42,10,'pickup','vyom01@gmail.com','980512','2025-10-31 09:05:49',1,'2025-10-31 08:55:49'),(43,10,'delivery','parampara37@gmail.com','499331','2025-10-31 09:07:03',0,'2025-10-31 08:57:02'),(44,15,'delivery','parampara37@gmail.com','774246','2025-11-02 13:54:31',0,'2025-11-02 13:44:31'),(45,4,'pickup','parth@gmail.com','218398','2025-11-02 13:59:21',0,'2025-11-02 13:49:20'),(46,4,'pickup','shrikantbhendekar2021@gmail.com','896890','2025-11-02 14:02:24',1,'2025-11-02 13:52:23'),(47,4,'delivery','shrikantbhendekar2021@gmail.com','029880','2025-11-02 14:02:53',1,'2025-11-02 13:52:52'),(48,15,'pickup','amartiwarilive@gmail.com','181172','2025-11-02 14:06:20',1,'2025-11-02 13:56:19'),(49,15,'delivery','amartiwarilive@gmail.com','411440','2025-11-02 14:07:09',1,'2025-11-02 13:57:09'),(50,21,'pickup','vyomjoshi37@gmail.com','077360','2025-11-03 06:42:48',1,'2025-11-03 06:32:48'),(51,21,'delivery','vyomjoshi37@gmail.com','576913','2025-11-03 06:43:23',1,'2025-11-03 06:33:22'),(52,10,'delivery','vyomjoshi37@gmail.com','331292','2025-11-04 07:23:52',1,'2025-11-04 07:13:51'),(53,21,'pickup','vyomjoshi37@gmail.com','888432','2025-11-04 09:49:33',1,'2025-11-04 09:39:33'),(54,21,'delivery','vyomjoshi37@gmail.com','567783','2025-11-04 09:50:14',1,'2025-11-04 09:40:14'),(55,3,'pickup','swaraj@gmail.com','520565','2025-12-22 05:33:59',0,'2025-12-22 05:23:59'),(56,3,'pickup','swaraj@gmail.com','769953','2025-12-22 05:34:07',0,'2025-12-22 05:24:06'),(57,3,'pickup','swaraj@gmail.com','606683','2025-12-22 05:40:16',0,'2025-12-22 05:30:16'),(58,13,'pickup','amartiwarilive@gmail.com','718959','2025-12-22 05:41:57',1,'2025-12-22 05:31:57'),(59,4,'pickup','amartiwarilive@gmail.com','235513','2025-12-22 09:41:15',1,'2025-12-22 09:31:14'),(60,4,'delivery','amartiwarilive@gmail.com','198385','2025-12-22 09:42:04',1,'2025-12-22 09:32:03'),(61,6,'pickup','shrungaremanisha22@gmail.com','229826','2025-12-31 09:38:07',1,'2025-12-31 09:28:06'),(62,6,'delivery','shrungaremanisha22@gmail.com','421411','2025-12-31 09:38:53',1,'2025-12-31 09:28:53'),(63,30,'pickup','jaykumarjoshi37@gmail.com','953377','2026-01-14 07:43:41',1,'2026-01-14 07:33:41'),(64,30,'delivery','jaykumarjoshi37@gmail.com','803785','2026-01-14 07:44:32',1,'2026-01-14 07:34:31'),(65,31,'pickup','amartiwarilive@gmail.com','082535','2026-03-11 07:18:04',1,'2026-03-11 07:08:04'),(66,31,'delivery','amartiwarilive@gmail.com','687191','2026-03-11 07:18:40',1,'2026-03-11 07:08:40'),(67,32,'pickup','jaykumarjoshi37@gmail.com','159479','2026-03-25 11:16:44',0,'2026-03-25 11:06:43'),(68,34,'pickup','ishantlog11@gmail.com','037107','2026-03-25 11:20:00',0,'2026-03-25 11:09:59'),(69,21,'pickup','ishantrk11@gmail.com','067372','2026-03-25 11:22:48',1,'2026-03-25 11:12:48'),(70,21,'delivery','ishantrk11@gmail.com','188497','2026-03-25 11:23:41',1,'2026-03-25 11:13:40');
/*!40000 ALTER TABLE `assignment_otps` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `campaign`
--

DROP TABLE IF EXISTS `campaign`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `campaign` (
  `id` int NOT NULL AUTO_INCREMENT,
  `ngo_id` int NOT NULL,
  `category_id` int DEFAULT NULL,
  `name` varchar(150) NOT NULL,
  `description` text,
  `status` varchar(50) DEFAULT 'Pending',
  `donors` int DEFAULT '0',
  `raised` decimal(12,2) DEFAULT '0.00',
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `ngo_id` (`ngo_id`),
  KEY `category_id` (`category_id`),
  CONSTRAINT `campaign_ibfk_1` FOREIGN KEY (`ngo_id`) REFERENCES `ngoregistration` (`id`) ON DELETE CASCADE,
  CONSTRAINT `campaign_ibfk_2` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `campaign`
--

LOCK TABLES `campaign` WRITE;
/*!40000 ALTER TABLE `campaign` DISABLE KEYS */;
INSERT INTO `campaign` VALUES (9,1,9,'food donation','Every meal matters. Your food donation can make a real difference in the lives of individuals and families facing hunger. By contributing fresh, non-perishable, or prepared food, you help us ensure that no one in our community goes to bed hungry.','Active',5,6000.00,'2025-10-22','2025-10-31','2025-10-27 08:13:43'),(10,2,11,'Clothes Donation','Your unused clothes can bring comfort, dignity, and hope to someone in need. We collect and distribute gently used and new clothing to underprivileged families, children, and individuals across communities.','Active',9,12000.00,'2025-10-24','2025-10-30','2025-10-27 08:15:59'),(11,5,NULL,'Medicine Donation','','Active',9,5600.00,'2025-10-26','2025-10-30','2025-10-28 13:19:40'),(12,4,NULL,'clean road','','Active',8,7500.00,'2025-12-25','2025-12-30','2025-12-22 09:17:39'),(14,7,NULL,'clean lakes','asdfghjkl','Active',5,1000.00,'2026-01-15','2026-01-30','2026-01-14 07:24:03'),(18,4,NULL,'clean lakes','clean lakes ','Active',10,1000.00,'2026-03-20','2026-03-25','2026-03-18 08:47:57'),(19,8,NULL,'clean road','clean roads','Active',10,1000.00,'2026-03-15','2026-03-25','2026-03-18 08:50:45'),(20,1,NULL,'asdfgh','dfghjkertyuio','Active',10,1000.00,'2026-03-20','2026-03-25','2026-03-19 07:39:27'),(22,1,NULL,'lakes or roads','asdfgyhuqwertyui','Active',10,1000.00,'2026-03-25','2026-03-27','2026-03-24 10:11:29');
/*!40000 ALTER TABLE `campaign` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `categories`
--

DROP TABLE IF EXISTS `categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `categories` (
  `id` int NOT NULL AUTO_INCREMENT,
  `ngo_id` int NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` text,
  `active` tinyint(1) DEFAULT '1',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `image` varchar(255) DEFAULT NULL,
  `donation_type` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ngo_id` (`ngo_id`),
  CONSTRAINT `categories_ibfk_1` FOREIGN KEY (`ngo_id`) REFERENCES `ngoregistration` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `categories`
--

LOCK TABLES `categories` WRITE;
/*!40000 ALTER TABLE `categories` DISABLE KEYS */;
INSERT INTO `categories` VALUES (9,1,'Food Donation','Every meal matters. Your food donation can make a real difference in the lives of individuals and families facing hunger. By contributing fresh, non-perishable, or prepared food, you help us ensure that no one in our community goes to bed hungry.',1,'2025-10-27 07:29:26','Food_donation.jpg','food'),(10,1,'Money Donation','Every contribution you make helps us continue our mission to support those in need and create lasting social impact.We believe that compassion in action can transform lives—and your financial support makes it possible.',1,'2025-10-27 07:31:04','cloth_donate.jpg','money'),(11,1,'Clothes Donation','Your unused clothes can bring comfort, dignity, and hope to someone in need. We collect and distribute gently used and new clothing to underprivileged families, children, and individuals across communities.',1,'2025-10-27 07:33:05','money_donate.jpg',NULL),(12,1,'Medicine Donation','Your contribution helps ensure that no one suffers simply because they cannot afford the treatment they need. By donating unused (but unexpired) medicines or medical supplies, you help us bring health, relief, and hope to people who need it most.',1,'2025-10-27 07:33:56','medicine_donate.jpg',NULL),(13,2,'Goods Donation','From household essentials to educational materials, your generosity allows us to support communities facing hardship and empower them to rebuild their lives. Instead of letting useful items go unused, give them a new purpose — and help us create a cycle of compassion and sustainability.',1,'2025-10-27 07:57:59','goods_donate.jpg','goods'),(14,4,'Environmental Protection Donation','Our planet needs us now more than ever. We’re committed to protecting the environment through tree planting, waste management, clean-up drives, and sustainable development initiatives. But we can’t do it alone—your support helps us continue this vital work',1,'2025-10-27 08:04:40','environmental_protection.jpg',NULL),(15,4,'money donation','',1,'2025-10-28 07:40:25','money_donate.jpg',NULL),(16,5,'Food Donation','Every meal matters. Your food donation can make a real difference in the lives of individuals and families facing hunger. By contributing fresh, non-perishable, or prepared food, you help us ensure that no one in our community goes to bed hungry.',1,'2025-10-28 09:14:22','Food_donation.jpg',NULL),(17,6,'Food Donation','Every meal matters. Your food donation can make a real difference in the lives of individuals and families facing hunger. By contributing fresh, non-perishable, or prepared food, you help us ensure that no one in our community goes to bed hungry.',1,'2025-10-28 09:15:05','Food_donation.jpg',NULL),(18,4,'Goods Donation','asdfghjk',0,'2025-12-24 05:49:06','porsche-911-gt3-rs-white_3840x2560_xtrafondos.com.jpg',NULL),(19,1,'Goods Donation','Need 10 days ration of homeless people',1,'2025-12-31 09:20:32','Python_Coder_Certificate.png',NULL),(20,7,'food donation','qwertyuiopsdfghjklxcvbn',1,'2026-01-14 07:24:54','horse_32.png',NULL);
/*!40000 ALTER TABLE `categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `donations`
--

DROP TABLE IF EXISTS `donations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `donations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `donation_type` varchar(30) NOT NULL,
  `amount` decimal(12,2) DEFAULT NULL,
  `item_name` varchar(150) DEFAULT NULL,
  `quantity` int DEFAULT NULL,
  `payment_method` varchar(50) DEFAULT NULL,
  `notes` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `donations`
--

LOCK TABLES `donations` WRITE;
/*!40000 ALTER TABLE `donations` DISABLE KEYS */;
/*!40000 ALTER TABLE `donations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ngoregistration`
--

DROP TABLE IF EXISTS `ngoregistration`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ngoregistration` (
  `id` int NOT NULL AUTO_INCREMENT,
  `ngo_name` varchar(255) NOT NULL,
  `contact_person` varchar(150) DEFAULT NULL,
  `contact_email` varchar(150) DEFAULT NULL,
  `contact_phone` varchar(20) DEFAULT NULL,
  `registration_number` varchar(100) DEFAULT NULL,
  `date_of_registration` date DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  `ngo_website` varchar(255) DEFAULT NULL,
  `ngo_certificate` varchar(255) DEFAULT NULL,
  `ngo_logo` varchar(255) DEFAULT NULL,
  `password` varchar(255) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ngoregistration`
--

LOCK TABLES `ngoregistration` WRITE;
/*!40000 ALTER TABLE `ngoregistration` DISABLE KEYS */;
INSERT INTO `ngoregistration` VALUES (1,'hope bridge','Jaykumar Joshi','hopebridge@gmail.com','7666126392','54856','2025-10-01','4A, Mahabank Colony, Sai Nagar','','WhatsApp Image 2025-07-24 at 13.27.50_3412dcd4.jpg','jay_gath.JPG','pbkdf2:sha256:600000$7u9vQYFreJZisNca$ee15735437f0e8af095fc6f034d9d1a19594e4582ae81464e1fde5d071942b32'),(2,'parampara','amar tiwari','parampara37@gmail.com','7666126392','98754','2025-10-02','Shankar nagar rd, beside Blinkit store','','WhatsApp Image 2025-07-24 at 13.27.50_3412dcd4.jpg','jay_gath.JPG','pbkdf2:sha256:600000$dmFWTcx9RwmywxL3$6325b11e0645f85fbb2e1156169058520013a36cd73e1d082ba01608a2559a5a'),(3,'aastha','Amar Tiwari','amar@gmail.com','5867493210','45867','2025-06-01','Rathi nagar, Amravati','','code_image.jpg','new_proj_pic.jpg','pbkdf2:sha256:600000$OegjMZwZ7JrlvO8t$456c3f06d2acf05316736e5d8577e058a109538ea6ffbf6b41a15fda3c17e9e0'),(4,'smile','Amit Sawarkar','smile@gmail.com','7854693210','45856','2025-04-01','gadge nagar, Amravati','','mysql_ss.png','porsche-911-gt3-rs-white_3840x2560_xtrafondos.com.jpg','pbkdf2:sha256:600000$Mgh4bndgDaucxxZx$760d78fea925416f3da207cb01d9cd38b2498ab7a62b552eb954553eef8158ce'),(5,'helpage','Mamaji','helpage@gmail.com','9875641230','85967','2024-11-03','rajakamal, Amravati','','new_proj_pic.jpg','jay_gath.JPG','pbkdf2:sha256:600000$sXdIgYFg7imXIlL0$34875b5568b4be5e0714b02c9608b6746db99b59a12b61748ef9d6d401584ba8'),(6,'pratham','Vyom Joshi','pratham@gmail.com','5874693210','35629','2025-01-01','Rajapeth, Amravati','','markus-spiske-MI9-PY5cyNs-unsplash.jpg','jay_gath.JPG','pbkdf2:sha256:600000$CDXHrPmqA1a8ePxr$4f2894aa1c325aec4fabf1cbddb8c53d6ab896ee3161395fd8cfafc807fd13fe'),(7,'laksh','amit sir','laksh@gmail.com','8547585774','78945','2026-01-05','rathi nagar','','car_32.png','truck_32.png','scrypt:32768:8:1$RZblHKA0WlGyrSMi$b533ef88af1bc403ff6a0a23b04b34a6d2274f67a1b821990664ec3eb5163e22de556b70064458a6eeeff3029982cc0d3d308acfaf4047fae8ff8a9d862ebd98'),(8,'help age','jay joshi','jaykumarjoshi37@gmail.com','7666126392','56897','2025-03-15','shankar nagar','','god_plan.png','god_plan.png','scrypt:32768:8:1$iJzz6ycXSE7bhFHP$a56bc4086b494ac9abb74aca956b314b73f0a70781d636c7489a704a250d831737d8733e9a8fb79263cf9bb819a31a715d375dd948c99774f2899faceae6f2b2'),(9,'abc','amar','abc@gmail.com','5522330066','54478','2026-03-10','rathi nagar','','god_plan.png','god_plan.png','scrypt:32768:8:1$RdBdoe7ThC5s2MPj$a2341560fbdce124ef39a0a1a88eee4eaca74073ab052d8673566af3df1b839bce30159d1a36c7b0e7490f884fb830180389c5444e5f57d7ee13addf02474d9e');
/*!40000 ALTER TABLE `ngoregistration` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `ngo_id` int NOT NULL,
  `campaign_id` int NOT NULL,
  `message` varchar(255) NOT NULL,
  `is_read` tinyint(1) DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uniq_user_campaign` (`user_id`,`campaign_id`),
  KEY `ngo_id` (`ngo_id`),
  KEY `campaign_id` (`campaign_id`),
  CONSTRAINT `notifications_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `userregistration` (`id`) ON DELETE CASCADE,
  CONSTRAINT `notifications_ibfk_2` FOREIGN KEY (`ngo_id`) REFERENCES `ngoregistration` (`id`) ON DELETE CASCADE,
  CONSTRAINT `notifications_ibfk_3` FOREIGN KEY (`campaign_id`) REFERENCES `campaign` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications`
--

LOCK TABLES `notifications` WRITE;
/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
INSERT INTO `notifications` VALUES (13,2,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(14,4,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(15,6,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(16,14,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(17,7,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(18,13,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(19,15,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(20,10,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(21,16,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(22,12,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(23,8,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(24,5,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(25,9,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(26,1,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29'),(27,3,1,22,'hope bridge has raised a new campaign: lakes or roads',1,'2026-03-24 10:11:29'),(28,11,1,22,'hope bridge has raised a new campaign: lakes or roads',0,'2026-03-24 10:11:29');
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `platform_admin`
--

DROP TABLE IF EXISTS `platform_admin`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `platform_admin` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(100) NOT NULL,
  `email` varchar(150) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `phone` varchar(30) DEFAULT NULL,
  `about` text,
  `avatar` varchar(255) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `platform_admin`
--

LOCK TABLES `platform_admin` WRITE;
/*!40000 ALTER TABLE `platform_admin` DISABLE KEYS */;
INSERT INTO `platform_admin` VALUES (1,'Platform Admin','admin@platform.com','pbkdf2:sha256:600000$ZTiPEQVTQqb9Vxh5$54e68b2d27e773af7ca5713e5ffca5c7fd17a71da1f18cd655aeaf557656b8e5',NULL,NULL,NULL,'2025-10-28 08:13:04');
/*!40000 ALTER TABLE `platform_admin` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_donations`
--

DROP TABLE IF EXISTS `user_donations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_donations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `ngo_id` int NOT NULL,
  `category_id` int NOT NULL,
  `donation_type` varchar(50) NOT NULL,
  `amount` decimal(12,2) DEFAULT NULL,
  `items` text,
  `notes` text,
  `preferred_date` date DEFAULT NULL,
  `status` varchar(30) DEFAULT 'Pending',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `donation_image` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `ngo_id` (`ngo_id`),
  KEY `category_id` (`category_id`),
  CONSTRAINT `user_donations_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `userregistration` (`id`) ON DELETE CASCADE,
  CONSTRAINT `user_donations_ibfk_2` FOREIGN KEY (`ngo_id`) REFERENCES `ngoregistration` (`id`) ON DELETE CASCADE,
  CONSTRAINT `user_donations_ibfk_3` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=44 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_donations`
--

LOCK TABLES `user_donations` WRITE;
/*!40000 ALTER TABLE `user_donations` DISABLE KEYS */;
INSERT INTO `user_donations` VALUES (1,3,2,13,'money',500.00,NULL,NULL,'2025-10-28','Pending','2025-10-27 09:05:37',NULL),(2,3,1,10,'money',5000.00,NULL,NULL,'2025-10-27','Pending','2025-10-27 15:16:41',NULL),(3,3,1,9,'food',NULL,'rice',NULL,NULL,'Pending','2025-10-28 07:20:06',NULL),(4,3,1,10,'money',8542.00,NULL,NULL,NULL,'Pending','2025-10-28 07:25:24',NULL),(5,3,2,13,'goods',NULL,'blankets 5',NULL,NULL,'Completed','2025-10-28 07:25:58','new_proj_pic.jpg'),(8,3,2,13,'goods',NULL,'rice for 10 people',NULL,NULL,'Completed','2025-10-28 07:29:14','rice.jpg'),(9,3,2,13,'goods',NULL,'rice',NULL,NULL,'Pending','2025-10-28 07:30:34','rice.jpg'),(10,3,1,10,'money',322.00,NULL,NULL,NULL,'Pending','2025-10-28 07:31:21',NULL),(11,4,4,15,'money',456.00,NULL,NULL,NULL,'Pending','2025-10-28 08:20:11',NULL),(12,3,1,9,'food',NULL,'cooked rice for 10 people','cooked rice for 10 people',NULL,'Pending','2025-10-29 07:54:21',NULL),(13,3,4,15,'money',856.00,NULL,NULL,NULL,'Pending','2025-10-29 08:37:14',NULL),(14,3,4,14,'other',NULL,NULL,NULL,NULL,'Completed','2025-10-29 13:23:49',NULL),(15,4,2,13,'goods',NULL,'blanket 5',NULL,NULL,'Completed','2025-10-29 13:52:33','code_image.jpg'),(16,4,1,9,'food',NULL,'rice',NULL,NULL,'Completed','2025-10-29 14:12:58',NULL),(17,4,6,17,'food',NULL,'food for needy people','food for needy people',NULL,'Pending','2025-10-29 14:16:50',NULL),(18,3,4,15,'money',8500.00,NULL,NULL,NULL,'Paid','2025-10-30 07:48:36',NULL),(19,3,4,15,'money',586.00,NULL,NULL,NULL,'Paid','2025-10-31 06:43:50',NULL),(20,3,4,15,'money',500.00,NULL,NULL,NULL,'Paid','2025-10-31 06:59:49',NULL),(21,3,4,15,'money',777.00,NULL,NULL,NULL,'Paid','2025-10-31 07:05:15',NULL),(22,3,4,15,'money',373.00,NULL,NULL,NULL,'Paid','2025-10-31 07:07:42',NULL),(23,3,2,13,'goods',NULL,'sugar 10kg',NULL,NULL,'Pending','2025-10-31 07:28:32','markus-spiske-MI9-PY5cyNs-unsplash.jpg'),(24,3,2,13,'goods',NULL,'dry ration of 15 days',NULL,NULL,'Completed','2025-10-31 08:18:15','code_image.jpg'),(25,3,1,9,'food',NULL,'cooked meals for 10 people',NULL,NULL,'Pending','2025-10-31 08:18:58',NULL),(26,3,2,13,'goods',NULL,'wheat 10 kg',NULL,NULL,'Completed','2025-11-03 06:30:34','markus-spiske-MI9-PY5cyNs-unsplash.jpg'),(27,9,4,15,'money',753.00,NULL,NULL,NULL,'Paid','2025-12-22 05:21:58',NULL),(28,3,2,13,'goods',NULL,'sdfghjk',NULL,NULL,'Pending','2025-12-22 09:25:45','porsche-911-gt3-rs-white_3840x2560_xtrafondos.com.jpg'),(29,10,4,15,'money',852.00,NULL,NULL,NULL,'Paid','2025-12-22 09:35:56',NULL),(30,3,1,19,'goods',850.00,'asdfghjk',NULL,NULL,'Pending','2025-12-31 09:21:55',NULL),(31,3,4,15,'money',850.00,NULL,NULL,NULL,'Paid','2025-12-31 09:22:16',NULL),(32,3,1,19,'goods',NULL,'Need 10 days ration of homeless people',NULL,NULL,'Pending','2025-12-31 09:22:44','Dataset_Creator_Certificate.png'),(33,3,5,16,'food',NULL,'asdfghjkl',NULL,NULL,'Pending','2026-01-02 09:09:01',NULL),(34,3,5,16,'food',NULL,'sdfg',NULL,NULL,'Pending','2026-01-06 06:40:49',NULL),(35,11,1,9,'food',NULL,'dry ration for 10 days','aasdfghjwertyui',NULL,'Pending','2026-01-14 07:13:19',NULL),(36,11,7,20,'food',NULL,'asdfghjkl;','sdfghjkl',NULL,'Pending','2026-01-14 07:27:47',NULL),(37,11,7,20,'food',NULL,'sdfghjkl',NULL,NULL,'Pending','2026-01-14 07:30:30',NULL),(38,3,7,20,'food',NULL,'asdfghjk',NULL,NULL,'Completed','2026-01-14 07:32:11',NULL),(39,3,4,15,'money',400.00,NULL,NULL,NULL,'Paid','2026-03-11 07:02:04',NULL),(40,3,2,13,'goods',NULL,'rice 10 kg','sdfgh',NULL,'Completed','2026-03-11 07:05:46',NULL),(41,3,4,15,'money',44.00,NULL,NULL,NULL,'Paid','2026-03-18 09:06:42',NULL),(42,3,4,15,'money',900.00,NULL,NULL,NULL,'Paid','2026-03-19 07:34:59',NULL),(43,3,1,10,'money',1000.00,NULL,'sdfghjk',NULL,'Paid','2026-03-24 10:20:06',NULL);
/*!40000 ALTER TABLE `user_donations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `userlogin`
--

DROP TABLE IF EXISTS `userlogin`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `userlogin` (
  `id` int NOT NULL AUTO_INCREMENT,
  `email_id` varchar(150) NOT NULL,
  `user_password` varchar(255) NOT NULL,
  `user_id` int NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email_id` (`email_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `userlogin_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `userregistration` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `userlogin`
--

LOCK TABLES `userlogin` WRITE;
/*!40000 ALTER TABLE `userlogin` DISABLE KEYS */;
/*!40000 ALTER TABLE `userlogin` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `userregistration`
--

DROP TABLE IF EXISTS `userregistration`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `userregistration` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(100) NOT NULL,
  `email_id` varchar(150) NOT NULL,
  `mobile_number` varchar(30) DEFAULT NULL,
  `user_add` varchar(255) DEFAULT NULL,
  `user_password` varchar(255) NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `avatar` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email_id` (`email_id`),
  UNIQUE KEY `email_id_2` (`email_id`)
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `userregistration`
--

LOCK TABLES `userregistration` WRITE;
/*!40000 ALTER TABLE `userregistration` DISABLE KEYS */;
INSERT INTO `userregistration` VALUES (1,'vyom','vyom@gmail.com','7666126392','Shankar nagar rd, beside Blinkit store','pbkdf2:sha256:600000$igNYiFDlEFwt11Af$73ff1a12ead5d54d1809d6873c67cfff67e53dd5cf0ffd52a5cde4e301d4f333','2025-10-14 05:58:58',NULL),(2,'ayush','aayush@gmail.com','7385328580','4A, Mahabank Colony, Sai Nagar','pbkdf2:sha256:600000$0J3CX538YtXzH7VC$4f5d57a60bcc8c55ade720b5601e5e23419f5ad2b7816f1e4fc1eb6cf096707b','2025-10-14 06:01:23',NULL),(3,'vyom','vyom01@gmail.com','7894561230','rathi nagar','pbkdf2:sha256:600000$o8H4e3AgzsmIONfC$8387d27a375c9726b7462fbbc175d4a4700bfcdeb95bd9142fb5afc44679f990','2025-10-14 06:07:45','porsche-911-gt3-rs-white_3840x2560_xtrafondos.com.jpg'),(4,'amar','amar01@gmail.com','9875461230','4A, Mahabank Colony, Sai Nagar','pbkdf2:sha256:600000$jn3htGr7Adj15qQ8$69e4cdd1daafbf36068147173535b6bafc6ed0ed34a0ca744b2a73036aaed56d','2025-10-14 06:42:50','passport_jay_enhance_compressed.png'),(5,'shubh','shubh@gmail.com','8759462130','rathi nagar, amravati','pbkdf2:sha256:600000$njwF4gT4YG52zak9$84bdb260ed5f331b598228dbf981fbb71b29be6d2a2515e5f902568c92659cf9','2025-10-14 06:47:56',NULL),(6,'amit','amit@gmail.com','8795462310','rathi nagar, amravati','pbkdf2:sha256:600000$fuCdR7lkvjKuLrrU$9d33fe07ff2f947b3d05f0b2bd51f9ba7b9c91f2d8baaced6815c1af9c4acc32','2025-10-14 06:49:41',NULL),(7,'Ankit Mohta','ankitmohta@gmail.com','8759462130','nawathe, Amravati','pbkdf2:sha256:600000$5Qj57hiPhzaiPKV8$c138edc603b622091fcaacb956b4211c1839bb110a8f2f2beaf6cdc952ea9901','2025-10-17 13:30:13',NULL),(8,'shrikant','shrikant@gmail.com','8975461230','sai nagar, Amravati','pbkdf2:sha256:600000$fy9DuULgiqPQQ02j$e37deeffb1c97519f627e2f363111ad925df4e2057abb2b6b20333c54c2b1661','2025-10-22 13:57:25',NULL),(9,'shubh','shubh1@gmail.com','7458963210','lkjhgfdsa','scrypt:32768:8:1$RyGZbiHIRpYffrDf$e4d8e61eecdaf22d798d718bcc89bbca55b7f090b36032e8457d2e254fe803b77e7e85467b28c38876014a35879040153cfd722073670e778b739d927607c0d7','2025-12-22 05:21:04','jay_gath.JPG'),(10,'manisha','manisha@gmail.com','789654130','aasdfghj','scrypt:32768:8:1$07L0gMLdcnfEgHd8$e8d2c6176025f2c9be15cd16958cabe8d79a96d26d5c5dab8434cf076081c7c4b974ff5c36f08928c544b658118fb7f7c67ebe69d75bb74965b61ae1ee0cb00a','2025-12-22 09:34:40','porsche-911-gt3-rs-white_3840x2560_xtrafondos.com.jpg'),(11,'yash','yash@gmail.com','7458963210','asdfgh','scrypt:32768:8:1$XQBncuoRClznHuEh$c49a500f66dcb04feaaed33a55c66fa7043b76ce21195f53f82c9d3463df61d3ced24dde8207e6419c1ded19a20442e240335e41c713a87bd2fafd035c8d5622','2026-01-14 07:11:19','jay_gath.JPG'),(12,'shivam verma','shivam@gmail.com','5522660033','paratwada','scrypt:32768:8:1$MxOjNhaG3taA2wfd$ab17e8be80e941fb938e80c9cb08b8ed9b259cead1485a64edcd7493316a2ade1beada80b6da58b92bee027838be9a84243763a4799bb2a33b5d9bc584aa576c','2026-03-18 08:51:30',NULL),(13,'Bgmi Gaming','bgmigaming365@gmail.com','','','google_login','2026-03-23 16:13:32','https://lh3.googleusercontent.com/a/ACg8ocLTH-aEAWyJeTIkCEJIzeuPOUU4wcLNtBbvALDRPnL6FYIvNA=s96-c'),(14,'amoraa','amora@gmail.com','5588996677','Shankar nagar rd, beside Blinkit store','scrypt:32768:8:1$hrToBjn4RcC4W6oq$4c53a253c68156da3e77f47b48a9cef949ecb4f9f12db25f6995982cf6b4f0207e97e9802be99d566072c3f3e2da62b9b9bbcaea0e0fecb55a8eb701053520d7','2026-03-23 16:17:09',NULL),(15,'CapricornHeights','capricornheights8@gmail.com',NULL,NULL,'google_login','2026-03-23 16:21:01','https://lh3.googleusercontent.com/a/ACg8ocIfsOQFw1oPR6x5FRFYsIPCaiqYh9KUWSDqqFgs5cd9x7x2DQ=s96-c'),(16,'My Project','mycollegeproject02@gmail.com',NULL,NULL,'google_login','2026-03-24 05:36:04','https://lh3.googleusercontent.com/a/ACg8ocIDX-MzvN9oXXPUIbKWsaPhCHFWpCXapYrhFVawFhZyh8k0iw=s96-c'),(17,'Ishant Kandalkar','ishantkandalkar11@gmail.com',NULL,NULL,'google_login','2026-03-24 10:16:06','https://lh3.googleusercontent.com/a/ACg8ocIIjMsrJnqqsw9oDxdXZPC9us9mW1-2vqojygnbcNUYKNhcitk=s96-c');
/*!40000 ALTER TABLE `userregistration` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `volunteer_assignments`
--

DROP TABLE IF EXISTS `volunteer_assignments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `volunteer_assignments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `ngo_id` int NOT NULL,
  `donation_id` int NOT NULL,
  `volunteer_id` int DEFAULT NULL,
  `status` varchar(30) DEFAULT 'Pending',
  `assigned_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uniq_donation` (`donation_id`),
  KEY `ngo_id` (`ngo_id`),
  CONSTRAINT `volunteer_assignments_ibfk_1` FOREIGN KEY (`ngo_id`) REFERENCES `ngoregistration` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `volunteer_assignments`
--

LOCK TABLES `volunteer_assignments` WRITE;
/*!40000 ALTER TABLE `volunteer_assignments` DISABLE KEYS */;
INSERT INTO `volunteer_assignments` VALUES (1,1,12,2,'Assigned','2025-10-29 13:19:45'),(2,1,3,9,'Assigned','2025-10-29 13:19:49'),(3,4,14,12,'Assigned','2025-12-22 05:23:22'),(4,2,15,17,'Completed','2025-11-02 13:55:55'),(5,2,9,14,'Assigned','2025-10-29 13:55:38'),(6,1,16,2,'Assigned','2026-01-03 12:19:17'),(8,6,17,16,'Assigned','2025-10-29 14:18:21'),(9,2,8,17,'In-Progress','2025-10-31 07:24:13'),(10,2,5,13,'Completed','2025-10-30 06:42:49'),(13,2,23,17,'In-Progress','2025-11-02 13:55:53'),(14,1,25,1,'Assigned','2025-10-31 08:19:44'),(15,2,24,26,'Assigned','2026-03-25 11:12:21'),(21,2,26,26,'Completed','2026-03-25 11:12:19'),(24,1,32,19,'Assigned','2025-12-31 09:24:27'),(25,1,30,19,'Assigned','2025-12-31 09:25:39'),(28,7,36,21,'Assigned','2026-01-14 07:28:28'),(29,7,37,21,'Assigned','2026-01-14 07:30:56'),(30,7,38,22,'Completed','2026-01-14 07:33:00'),(31,2,40,25,'Assigned','2026-03-25 11:09:38'),(32,1,35,24,'Assigned','2026-03-25 11:05:32'),(34,2,28,25,'Assigned','2026-03-25 11:09:40');
/*!40000 ALTER TABLE `volunteer_assignments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `volunteerregistration`
--

DROP TABLE IF EXISTS `volunteerregistration`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `volunteerregistration` (
  `id` int NOT NULL AUTO_INCREMENT,
  `full_name` varchar(150) NOT NULL,
  `gender` varchar(20) DEFAULT NULL,
  `age` int DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  `city` varchar(100) DEFAULT NULL,
  `state` varchar(100) DEFAULT NULL,
  `email` varchar(150) DEFAULT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `skills` varchar(255) DEFAULT NULL,
  `password` varchar(255) DEFAULT NULL,
  `avatar` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `volunteerregistration`
--

LOCK TABLES `volunteerregistration` WRITE;
/*!40000 ALTER TABLE `volunteerregistration` DISABLE KEYS */;
INSERT INTO `volunteerregistration` VALUES (6,'Suraj Tiwari','Male',25,'sai nagar','Amravati','Maharashtra','surajtiwari@gmail.com','8574963210','volunteer\r\n','pbkdf2:sha256:600000$5fnpiAYS2UmFkEMf$13a81923fe18825a83be611df53fe1ba18224cc8808ea4c4b33d0cce9a223049','AWS_DevOps_eng_certificate.jpg'),(7,'prem','Male',21,'Shankar nagar rd, beside Blinkit store','Amravati','Maharashtra','vyomjoshi37@gmail.com','07666126392','volunteer','pbkdf2:sha256:600000$vIb7W9OHqc5D7bZn$c44921db7ec0ffe570c9d3f8575dc92b760427563814eb9d94f513e275225564',NULL),(8,'shanki',NULL,NULL,'','','','shanki@gmail.com','4785693210','','pbkdf2:sha256:600000$q6IqiE9FSJP8xQs9$743af717fba93483d9ab8882acc73e325c96259742d37489ed2cd5fc71395b8a','jay_gath.JPG'),(9,'shrikant',NULL,NULL,NULL,NULL,NULL,'shrikant@gmail.com','8547693210',NULL,'pbkdf2:sha256:600000$K5crcZWSP2TObezL$13a3df9a66a427294595b832ff5ca651e64bc93071ae8e38b87d87df6fe8f58f',NULL),(10,'anand',NULL,NULL,NULL,NULL,NULL,'anand@gmail.com','9658741230',NULL,'pbkdf2:sha256:600000$S5Nm4EVbnxGSI3oe$969f0812dbbdf6f645033b352141a0b826da760221352a1fa344e3eb8199d02a',NULL),(11,'swaraj',NULL,NULL,NULL,NULL,NULL,'swaraj@gmail.com','4587963210',NULL,'pbkdf2:sha256:600000$5IwORxeojouHP6XH$d6d3c52c685867b8720189f5f8e19b6de329b369455be02b0052b44f20b581b2',NULL),(12,'prem',NULL,NULL,NULL,NULL,NULL,'vyomjoshi37@gmail.com','07666126392',NULL,'pbkdf2:sha256:600000$vIb7W9OHqc5D7bZn$c44921db7ec0ffe570c9d3f8575dc92b760427563814eb9d94f513e275225564',NULL),(13,'parth',NULL,NULL,'Shankar nagar rd, beside Blinkit store','Amravati','Maharashtra','shrikantbhendekar2021@gmail.com','07666126392','','pbkdf2:sha256:600000$i5l19Ko8R6hTTZC1$6f0d51ea4600afe40fddf8977674e78b141fc36378b1457bbcdccce1db7c3e4a','jay_upabove.jpg'),(14,'om',NULL,NULL,NULL,NULL,NULL,'om@gmail.com','8957462310',NULL,'pbkdf2:sha256:600000$XVbFcviIRVaxa6PM$c59cae0577fb4965c1efd8cfeb6d41ef72a894be050c543507b11eb105a747d8',NULL),(15,'harsh',NULL,NULL,NULL,NULL,NULL,'harsh@gmail.com','6857493210',NULL,'pbkdf2:sha256:600000$GliDZxxBnMNXK8Ab$2ab39f0dfc9f9ac028183352f5d0f4a518b5fd12cded5d1441dc2e2fa8150ca8',NULL),(16,'jay',NULL,NULL,NULL,NULL,NULL,'amartiwarilive@gmail.com','7666126392',NULL,'pbkdf2:sha256:600000$ASZUaLwbvCkGqMbz$14a2120f17c8053b00ab2fcec4be36992c894c164bdcfa89eb3a25e2aff916cb',NULL),(17,'amar',NULL,NULL,NULL,NULL,NULL,'amar@gmail.com','748963210',NULL,'scrypt:32768:8:1$EhAHUyXeIut18Yrd$cebf2b5445f8b59831be4fbfdd9c31482ecae895c3468409edb5d3b868806a459910e97572d73baee1a1e544d28a2d06f7eb10fcb699f8e2ea17e163953362c8',NULL),(18,'manisha',NULL,NULL,'','','','manisha@gmail.com','7458962130','','scrypt:32768:8:1$torObEpN11BnlqZ7$35e6fe66ecfc97c1d6f24429c17f0fbabbf0d3f8cbbe6be5d2a752fd645eb79b26b2ca3163a5d16726282ed66c471bbb6e9ed71a3bfe84b9b377fa9a07a3c61a',NULL),(19,'abcd',NULL,NULL,NULL,NULL,NULL,'shrungaremanisha22@gmail.com','7452136089',NULL,'scrypt:32768:8:1$wWWkY9YgjgclaCjB$e5bb48250fb7f9d314e3eb36a35d6d6c7c5bac2f94d8ad12ce43f165b9eb797a4c57ecec6d7ebe51d3e689908f62857ced6fd4e7a817ed212bffe196b6c98db1',NULL),(20,'shreyash',NULL,NULL,'','','','shreyashtakale46@gmail.com','745856985','','scrypt:32768:8:1$sqMSZN8C22g5YtyV$786ef358d3af7289ffb861fcf89f885b60f8f52a9c98e5359f81849f025d215758ced55d3d7834b135963eb16d708d140307e6c130a081daa33fda5013c18173',NULL),(21,'jay',NULL,NULL,NULL,NULL,NULL,'jaykumarjoshi37@gmail.com','5566332244',NULL,'scrypt:32768:8:1$3bR1vsumGIZyNDkB$ec4ed536d701e1273e55b705dcbc1310a7361be6aab0a793cbd08bd58ce96ca80cc211d3226a575c1623b481508fc3b29a15523c8da27dbbc54770c0eb9ab2dc',NULL),(22,'raj',NULL,NULL,NULL,NULL,NULL,'raj@gmail.com','8855223366',NULL,'scrypt:32768:8:1$j863n4MW7VHBkb3B$473fc34812011021b5054151a24d45a20aa8b81a899ab40c2a54c3407fd3cc9e461fffd32c5077b9ce3e8b428b6804d07b8a82f2faa49fa179c7305e3ec3c0ab',NULL),(23,'ishant',NULL,NULL,NULL,NULL,NULL,'ishantlog11@gmail.com','5522336644',NULL,'scrypt:32768:8:1$T21ki8BNFRPjw9YW$736bdced58a879aed48851e2c3b726b1d9142e88b03b1c6bed5775d27c22beb5ccd627e4e95096200432143743290f636577d22c4df42eb1d7a0c298038fa37a',NULL),(24,'ishant11',NULL,NULL,NULL,NULL,NULL,'ishantrk11@gmail.com','6655441122',NULL,'scrypt:32768:8:1$yXlFrGKK81xxxJfW$e8cce79f83487510745340ab1435a0c644d35115eac577ebbb1db997b9a81329958e5faec0ea0e6b501ac36d029e7ff0703ec3a718863a3efac03cb2057fed91',NULL);
/*!40000 ALTER TABLE `volunteerregistration` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `volunteers`
--

DROP TABLE IF EXISTS `volunteers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `volunteers` (
  `id` int NOT NULL AUTO_INCREMENT,
  `ngo_id` int NOT NULL,
  `name` varchar(120) NOT NULL,
  `email` varchar(150) NOT NULL,
  `phone` varchar(30) DEFAULT NULL,
  `status` varchar(30) DEFAULT 'Active',
  `joined_on` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `ngo_id` (`ngo_id`),
  CONSTRAINT `volunteers_ibfk_1` FOREIGN KEY (`ngo_id`) REFERENCES `ngoregistration` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `volunteers`
--

LOCK TABLES `volunteers` WRITE;
/*!40000 ALTER TABLE `volunteers` DISABLE KEYS */;
INSERT INTO `volunteers` VALUES (1,1,'Jay Kishor Joshi','jayjoshi7385@gmail.com','7666126392','Active','2025-10-15 09:14:35'),(2,1,'Amar Tiwari','amar@gmail.com','8547963210','Active','2025-10-15 09:48:07'),(3,1,'amit','amit@gmail.com','8759462130','Active','2025-10-15 09:59:03'),(5,1,'Suraj','surajtiwari@gmail.com','5478963210','Active','2025-10-16 05:54:56'),(6,4,'Jaykumar Joshi','jaykumarjoshi37@gmail.com','7666126392','Active','2025-10-16 07:28:05'),(7,1,'shivam verma','shivam@gmail.com','8486759321','Active','2025-10-28 07:53:00'),(8,1,'ammu','ammutiwari@gmail.com','5874693210','Active','2025-10-28 12:30:11'),(9,1,'anand','anand@gmail.com','9658741230','Active','2025-10-28 12:32:02'),(10,1,'shrikant','shrikant@gmail.com','8547693210','Active','2025-10-28 12:35:50'),(11,1,'shanki','shanki@gmail.com','4785693210','Active','2025-10-28 12:56:35'),(12,4,'swaraj','swaraj@gmail.com','4587963210','Active','2025-10-29 07:11:27'),(13,2,'prem','vyomjoshi37@gmail.com','07666126392','Active','2025-10-29 13:22:27'),(14,2,'parth','shrikantbhendekar2021@gmail.com','07666126392','Active','2025-10-29 13:55:32'),(15,1,'om','om@gmail.com','8957462310','Active','2025-10-29 14:15:09'),(16,6,'harsh','harsh@gmail.com','6857493210','Active','2025-10-29 14:18:18'),(17,2,'jay','amartiwarilive@gmail.com','7666126392','Active','2025-10-31 07:23:55'),(18,4,'amar','amar@gmail.com','748963210','Active','2025-12-24 05:54:23'),(19,1,'manisha','manisha@gmail.com','7458962130','Active','2025-12-31 09:24:13'),(20,1,'abcd','shrungaremanisha22@gmail.com','7452136089','Active','2025-12-31 09:27:15'),(21,7,'shreyash','shreyash@gmail.com','745856985','Active','2026-01-14 07:26:04'),(22,7,'om','jaykumarjoshi37@gmail.com','7458963210','Active','2026-01-14 07:32:53'),(23,1,'raj','raj@gmail.com','8855223366','Active','2026-03-11 06:59:14'),(24,1,'jay','jaykumarjoshi37@gmail.com','5566332244','Active','2026-03-25 11:05:02'),(25,2,'ishant','ishantlog11@gmail.com','5522336644','Active','2026-03-25 11:09:28'),(26,2,'ishant11','ishantrk11@gmail.com','6655441122','Active','2026-03-25 11:12:15');
/*!40000 ALTER TABLE `volunteers` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-03-25 17:10:30
