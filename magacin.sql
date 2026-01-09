-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Jun 02, 2025 at 04:41 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.0.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `magacin`
--

DELIMITER $$
--
-- Functions
--
CREATE DEFINER=`root`@`localhost` FUNCTION `assetBrojMeseca` (`id_asset` INT, `godina` INT) RETURNS INT(11) DETERMINISTIC BEGIN
	DECLARE meseci int;
    SELECT COUNT(*) INTO meseci
    FROM (
    SELECT DISTINCT MONTH(datum)
    FROM `expenditure`
    WHERE tip_trans='ISSUING' AND YEAR(datum)=godina AND asset_id=id_asset) as t1;
    RETURN meseci;
END$$

CREATE DEFINER=`root`@`localhost` FUNCTION `datumKolicina` (`id_asset` INT, `datum_izdavanje` DATE) RETURNS INT(11) DETERMINISTIC BEGIN
	DECLARE rez int;
    SELECT SUM(kolicina) INTO rez
    FROM `expenditure`
    WHERE tip_trans='ISSUING' AND datum=datum_izdavanje AND asset_id=id_asset
    GROUP BY asset_id, datum;
    RETURN rez;
END$$

CREATE DEFINER=`root`@`localhost` FUNCTION `kolicinaAverageGodisnje` (`id_asset` INT, `godina` INT) RETURNS FLOAT DETERMINISTIC BEGIN
	DECLARE suma float;
    DECLARE meseci int;
    SELECT kolicinaTotalGodisnje(id_asset, godina) INTO suma;
    SELECT assetBrojMeseca(id_asset, godina) INTO meseci;
    IF meseci > 0 THEN
    	RETURN ROUND(suma / meseci, 2);
    ELSE
    	RETURN 0;
    END IF;
END$$

CREATE DEFINER=`root`@`localhost` FUNCTION `kolicinaAverageMesecno` (`id_asset` INT, `mesec` INT, `godina` INT) RETURNS FLOAT DETERMINISTIC BEGIN
	DECLARE rez float;
    SET rez = IFNULL(
    (SELECT ROUND(AVG(kolicina), 2)
    FROM `expenditure`
    WHERE tip_trans='ISSUING' AND YEAR(datum)=godina AND MONTH(datum)=mesec AND asset_id=id_asset
    GROUP BY asset_id), 0);
    RETURN rez;
END$$

CREATE DEFINER=`root`@`localhost` FUNCTION `kolicinaAverageOpseg` (`id_asset` INT, `datum_pre` DATE, `datum_posle` DATE) RETURNS FLOAT DETERMINISTIC BEGIN
	DECLARE rez float;
    SET rez = IFNULL((SELECT ROUND(AVG(kolicina), 2)
    FROM `expenditure`
    WHERE datum>=datum_pre AND datum<=datum_posle AND asset_id=id_asset
    GROUP BY asset_id), 0);
    RETURN rez;
END$$

CREATE DEFINER=`root`@`localhost` FUNCTION `kolicinaTotalGodisnje` (`id_asset` INT, `godina` INT) RETURNS INT(11) DETERMINISTIC BEGIN
	DECLARE rez int;
    SET rez = IFNULL(
    (SELECT SUM(kolicina)
    FROM `expenditure`
    WHERE tip_trans='ISSUING' AND YEAR(datum)=godina AND asset_id=id_asset
    GROUP BY asset_id), 0);
    RETURN rez;
END$$

CREATE DEFINER=`root`@`localhost` FUNCTION `kolicinaTotalMesecno` (`id_asset` INT, `mesec` INT, `godina` INT) RETURNS INT(11) DETERMINISTIC BEGIN
	DECLARE rez int;
    SET rez = IFNULL(
    (SELECT SUM(kolicina)
    FROM `expenditure`
    WHERE tip_trans='ISSUING' AND YEAR(datum)=godina AND MONTH(datum)=mesec AND asset_id=id_asset
    GROUP BY asset_id), 0);
    RETURN rez;
END$$

CREATE DEFINER=`root`@`localhost` FUNCTION `kolicinaTotalMesecnoNull` (`id_asset` INT, `mesec` INT, `godina` INT) RETURNS INT(11) DETERMINISTIC BEGIN
	DECLARE rez int;
    SELECT SUM(kolicina) INTO rez
    FROM `expenditure`
    WHERE tip_trans='ISSUING' AND YEAR(datum)=godina AND MONTH(datum)=mesec AND asset_id=id_asset
    GROUP BY asset_id;
    RETURN rez;
END$$

CREATE DEFINER=`root`@`localhost` FUNCTION `kolicinaTotalOpseg` (`id_asset` INT, `datum_pre` DATE, `datum_posle` DATE) RETURNS INT(11) DETERMINISTIC BEGIN
	DECLARE rez int;
    SET rez = IFNULL((SELECT SUM(kolicina)
    FROM `expenditure`
    WHERE datum>=datum_pre AND datum<=datum_posle AND asset_id=id_asset
    GROUP BY asset_id), 0);
    RETURN rez;
END$$

DELIMITER ;

-- --------------------------------------------------------

--
-- Table structure for table `asset`
--

CREATE TABLE `asset` (
  `asset_id` int(11) NOT NULL,
  `item_number` varchar(10) DEFAULT NULL,
  `opis_robe` varchar(100) DEFAULT NULL,
  `jedinica` varchar(10) DEFAULT NULL,
  `kolicina` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_general_ci;

--
-- Dumping data for table `asset`
--

INSERT INTO `asset` (`asset_id`, `item_number`, `opis_robe`, `jedinica`, `kolicina`) VALUES
(6, 'OF17860', 'SECER kg / bilo koji proizvodjac', '1kg', 0),
(7, 'OF24263', 'NESCAFE konzerva od 250 gr', 'konz.', 0),
(8, 'OF24283', 'FILTER KAFA 250 gr', 'komad', 0),
(9, 'OF17832', 'KAFA DE LUXE ZIP 200G GRAND', 'komad', 0),
(10, 'OF19926', 'MLEKO PKB dugotrajno 1 litar ili 0.5  (Imlek ili Dukat)', 'komad', 0),
(11, 'OF15252', 'CAJ Kamilica/Čaj - filter kesice  MILFORD ili TEEKANNE', 'komad', 0),
(12, 'OF16195', 'CAJ Nana/Čaj - filter kesice  MILFORD ili TEEKANNE', 'komad', 0),
(13, 'OF17826', 'CAJ  Earl Grey/Čaj - filter kesice  MILFORD ili TEEKANNE', 'komad', 0),
(14, 'OF12351', 'KISELA VODA-KNJAZ MILOS 1.5 L', 'komad', 0),
(15, 'OF15958', 'DOMESTOS PINK FRESH 750ML / moze I zuti ili plavi koji ima', 'komad', 0),
(16, 'OF11610', 'AXEL ZA ODMAŠ SG 750ML SIMCHEM', 'komad', 0),
(17, 'OF12877', 'MISTER PROPER TECNI za pod 1 L/ moze i AJAX za pod', 'komad', 0),
(18, 'OF15255', 'AXEL KAL 500ML SIMCHEM', 'komad', 0),
(19, 'OF12870', 'MR MUSCOLO KUPATILO 500ML JOHNSON', 'komad', 0),
(20, 'OF16247', 'AJAX VINEG&GRAP STAK 750ML PALMOLIV', 'komad', 0),
(21, 'OF24440', 'PRONTO ANTISTATIC SPR 300ML JOHNSON', 'komad', 0),
(22, 'SS18380', 'RUKAVICE SENSITIVE 8 M VILEDA', 'komad', 0),
(23, 'OF18037', 'KRPA TRULEX 3/1 VILEDA', 'komad', 0),
(24, 'OF12264', 'MELITA FILTER PAPIR ZA KAFU 1 x 4/40', 'komad', 0),
(25, 'OF13658', 'BREF DUO AC ORAN&HONN 60ML/ OSVEZIVAC ZA WC SOLJU', 'komad', 0),
(26, 'OF16077', 'BRISKO ULOZAK  / MOP PAD', 'komad', 0),
(27, 'PP10032', 'TOALET PAPIR 36 KOM/ TOILET PAPER 36 PCS', 'komad', 0),
(28, 'PP17886', 'UBRUSI 15 KOM/ PAPER TOWLES 15 PCS', 'komad', 0),
(29, 'OF15254', 'CIF TECNI VIM/ KITCHEN LIQUID CLEANER', 'komad', 0),
(30, 'OF24455', 'OSVEZIVAC PROSTORIJA AW ANTI TABAC SPREJ 300', 'komad', 0),
(31, 'OF16218', 'KRPA MAGIČNA TOP STAR INTERCLEAN', 'komad', 0),
(32, 'OF11584', 'KESA ZA SM 40L HDPE 12/1 142 INTERC', 'komad', 0),
(33, 'OF416340', 'KESA ZA SM 120L HDPE 8/1 098 INTERC', 'komad', 0),
(34, 'OF16016', 'FAIRY SUD APPLE 1L P&G', 'komad', 0),
(35, 'OF12905', 'SUNĐER GLITZI DUAL 2/1 VILEDA', 'komad', 0),
(36, 'ME15620', 'ALCOHOL 1L bilo koji proizvodjac', 'komad', 0),
(37, 'PC14175', 'KREMA ZA RUKE ATRIX 100ML NIVEA', 'komad', 0),
(38, 'OF15256', 'CALGONIT TBL POW RE 90KOM BENCKISER', 'kutija', 0),
(39, 'OF15257', 'CALGONIT SO 1,5KG BENKISER', 'kutija', 0),
(40, 'OF12890', 'CALGONIT SJAJ 500ML BENKISER', 'kutija', 0),
(41, '', 'LIMUNTUS', 'komad', 0);

-- --------------------------------------------------------

--
-- Table structure for table `expenditure`
--

CREATE TABLE `expenditure` (
  `expenditure_id` int(11) NOT NULL,
  `asset_id` int(11) DEFAULT NULL,
  `datum` date DEFAULT NULL,
  `kolicina` int(11) DEFAULT NULL,
  `tip_trans` enum('ISSUING','RECEIVING') DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_general_ci;

--
-- Dumping data for table `expenditure`
--

INSERT INTO `expenditure` (`expenditure_id`, `asset_id`, `datum`, `kolicina`, `tip_trans`) VALUES
(1, 6, '2025-01-09', 3, 'ISSUING'),
(2, 7, '2025-01-09', 2, 'ISSUING'),
(3, 7, '2025-01-20', 2, 'ISSUING'),
(4, 8, '2025-01-09', 9, 'ISSUING'),
(5, 8, '2025-01-20', 6, 'ISSUING'),
(6, 8, '2025-01-27', 9, 'ISSUING'),
(7, 9, '2025-01-09', 14, 'ISSUING'),
(8, 9, '2025-01-20', 15, 'ISSUING'),
(9, 9, '2025-01-27', 14, 'ISSUING'),
(10, 10, '2025-01-09', 12, 'ISSUING'),
(11, 10, '2025-01-20', 18, 'ISSUING'),
(12, 10, '2025-01-27', 12, 'ISSUING'),
(13, 11, '2025-01-09', 3, 'ISSUING'),
(14, 11, '2025-01-20', 3, 'ISSUING'),
(15, 12, '2025-01-09', 3, 'ISSUING'),
(16, 12, '2025-01-20', 3, 'ISSUING'),
(17, 13, '2025-01-09', 3, 'ISSUING'),
(18, 13, '2025-01-20', 2, 'ISSUING'),
(19, 14, '2025-01-09', 6, 'ISSUING'),
(20, 16, '2025-01-27', 1, 'ISSUING'),
(21, 18, '2025-01-27', 1, 'ISSUING'),
(22, 20, '2025-01-20', 3, 'ISSUING'),
(23, 23, '2025-01-09', 3, 'ISSUING'),
(24, 23, '2025-01-20', 3, 'ISSUING'),
(25, 23, '2025-01-27', 3, 'ISSUING'),
(26, 24, '2025-01-09', 3, 'ISSUING'),
(27, 29, '2025-01-09', 1, 'ISSUING'),
(28, 31, '2025-01-09', 3, 'ISSUING'),
(29, 31, '2025-01-20', 3, 'ISSUING'),
(30, 32, '2025-01-09', 3, 'ISSUING'),
(31, 32, '2025-01-20', 8, 'ISSUING'),
(32, 32, '2025-01-27', 3, 'ISSUING'),
(33, 33, '2025-01-09', 3, 'ISSUING'),
(34, 33, '2025-01-20', 3, 'ISSUING'),
(35, 33, '2025-01-27', 3, 'ISSUING'),
(36, 34, '2025-01-09', 3, 'ISSUING'),
(37, 34, '2025-01-20', 1, 'ISSUING'),
(38, 35, '2025-01-09', 3, 'ISSUING'),
(39, 35, '2025-01-20', 3, 'ISSUING'),
(40, 35, '2025-01-27', 3, 'ISSUING'),
(41, 38, '2025-01-09', 1, 'ISSUING'),
(42, 39, '2025-01-09', 1, 'ISSUING'),
(43, 40, '2025-01-09', 1, 'ISSUING'),
(44, 41, '2025-01-09', 12, 'ISSUING'),
(45, 41, '2025-01-20', 6, 'ISSUING'),
(46, 41, '2025-01-27', 6, 'ISSUING'),
(47, 6, '2025-02-24', 2, 'ISSUING'),
(48, 7, '2025-02-18', 2, 'ISSUING'),
(49, 7, '2025-02-24', 2, 'ISSUING'),
(50, 8, '2025-02-03', 8, 'ISSUING'),
(51, 8, '2025-02-18', 8, 'ISSUING'),
(52, 8, '2025-02-24', 9, 'ISSUING'),
(53, 9, '2025-02-03', 14, 'ISSUING'),
(54, 9, '2025-02-18', 16, 'ISSUING'),
(55, 9, '2025-02-24', 14, 'ISSUING'),
(56, 10, '2025-02-03', 16, 'ISSUING'),
(57, 10, '2025-02-18', 24, 'ISSUING'),
(58, 10, '2025-02-24', 24, 'ISSUING'),
(59, 11, '2025-02-03', 3, 'ISSUING'),
(60, 11, '2025-02-24', 3, 'ISSUING'),
(61, 12, '2025-02-03', 3, 'ISSUING'),
(62, 12, '2025-02-24', 3, 'ISSUING'),
(63, 13, '2025-02-03', 2, 'ISSUING'),
(64, 13, '2025-02-24', 3, 'ISSUING'),
(65, 14, '2025-02-18', 12, 'ISSUING'),
(66, 14, '2025-02-24', 6, 'ISSUING'),
(67, 16, '2025-02-24', 1, 'ISSUING'),
(68, 20, '2025-02-03', 3, 'ISSUING'),
(69, 21, '2025-02-24', 1, 'ISSUING'),
(70, 23, '2025-02-03', 3, 'ISSUING'),
(71, 23, '2025-02-18', 3, 'ISSUING'),
(72, 23, '2025-02-24', 3, 'ISSUING'),
(73, 26, '2025-02-24', 1, 'ISSUING'),
(74, 29, '2025-02-24', 1, 'ISSUING'),
(75, 31, '2025-02-03', 3, 'ISSUING'),
(76, 31, '2025-02-24', 3, 'ISSUING'),
(77, 32, '2025-02-03', 5, 'ISSUING'),
(78, 32, '2025-02-18', 6, 'ISSUING'),
(79, 32, '2025-02-24', 3, 'ISSUING'),
(80, 33, '2025-02-03', 4, 'ISSUING'),
(81, 34, '2025-02-03', 3, 'ISSUING'),
(82, 34, '2025-02-18', 2, 'ISSUING'),
(83, 34, '2025-02-24', 3, 'ISSUING'),
(84, 35, '2025-02-03', 3, 'ISSUING'),
(85, 35, '2025-02-18', 3, 'ISSUING'),
(86, 35, '2025-02-24', 3, 'ISSUING'),
(87, 38, '2025-02-24', 1, 'ISSUING'),
(88, 41, '2025-02-03', 6, 'ISSUING'),
(89, 41, '2025-02-24', 12, 'ISSUING'),
(90, 6, '2025-03-03', 2, 'ISSUING'),
(91, 6, '2025-03-10', 2, 'ISSUING'),
(92, 6, '2025-03-17', 1, 'ISSUING'),
(93, 6, '2025-03-24', 1, 'ISSUING'),
(94, 7, '2025-03-03', 3, 'ISSUING'),
(95, 7, '2025-03-10', 2, 'ISSUING'),
(96, 7, '2025-03-17', 2, 'ISSUING'),
(97, 7, '2025-03-24', 2, 'ISSUING'),
(98, 7, '2025-03-31', 1, 'ISSUING'),
(99, 8, '2025-03-03', 8, 'ISSUING'),
(100, 8, '2025-03-10', 6, 'ISSUING'),
(101, 8, '2025-03-17', 8, 'ISSUING'),
(102, 8, '2025-03-24', 9, 'ISSUING'),
(103, 8, '2025-03-31', 8, 'ISSUING'),
(104, 9, '2025-03-03', 13, 'ISSUING'),
(105, 9, '2025-03-10', 14, 'ISSUING'),
(106, 9, '2025-03-17', 16, 'ISSUING'),
(107, 9, '2025-03-24', 14, 'ISSUING'),
(108, 9, '2025-03-31', 12, 'ISSUING'),
(109, 10, '2025-03-03', 24, 'ISSUING'),
(110, 10, '2025-03-10', 12, 'ISSUING'),
(111, 10, '2025-03-17', 16, 'ISSUING'),
(112, 10, '2025-03-24', 24, 'ISSUING'),
(113, 10, '2025-03-31', 12, 'ISSUING'),
(114, 11, '2025-03-10', 3, 'ISSUING'),
(115, 11, '2025-03-17', 3, 'ISSUING'),
(116, 12, '2025-03-10', 3, 'ISSUING'),
(117, 12, '2025-03-17', 3, 'ISSUING'),
(118, 13, '2025-03-10', 3, 'ISSUING'),
(119, 13, '2025-03-17', 3, 'ISSUING'),
(120, 14, '2025-03-03', 6, 'ISSUING'),
(121, 14, '2025-03-17', 12, 'ISSUING'),
(122, 14, '2025-03-24', 6, 'ISSUING'),
(123, 14, '2025-03-31', 6, 'ISSUING'),
(124, 20, '2025-03-17', 1, 'ISSUING'),
(125, 23, '2025-03-10', 3, 'ISSUING'),
(126, 23, '2025-03-17', 3, 'ISSUING'),
(127, 23, '2025-03-24', 3, 'ISSUING'),
(128, 23, '2025-03-31', 3, 'ISSUING'),
(129, 24, '2025-03-17', 1, 'ISSUING'),
(130, 25, '2025-03-24', 4, 'ISSUING'),
(131, 32, '2025-03-03', 5, 'ISSUING'),
(132, 32, '2025-03-10', 3, 'ISSUING'),
(133, 32, '2025-03-17', 5, 'ISSUING'),
(134, 32, '2025-03-24', 3, 'ISSUING'),
(135, 32, '2025-03-31', 5, 'ISSUING'),
(136, 33, '2025-03-03', 3, 'ISSUING'),
(137, 33, '2025-03-10', 3, 'ISSUING'),
(138, 33, '2025-03-17', 3, 'ISSUING'),
(139, 33, '2025-03-24', 3, 'ISSUING'),
(140, 33, '2025-03-31', 2, 'ISSUING'),
(141, 34, '2025-03-03', 2, 'ISSUING'),
(142, 34, '2025-03-10', 3, 'ISSUING'),
(143, 34, '2025-03-17', 2, 'ISSUING'),
(144, 34, '2025-03-24', 3, 'ISSUING'),
(145, 34, '2025-03-31', 2, 'ISSUING'),
(146, 35, '2025-03-03', 3, 'ISSUING'),
(147, 35, '2025-03-10', 3, 'ISSUING'),
(148, 35, '2025-03-17', 3, 'ISSUING'),
(149, 35, '2025-03-24', 3, 'ISSUING'),
(150, 35, '2025-03-31', 3, 'ISSUING'),
(151, 36, '2025-03-24', 3, 'ISSUING'),
(152, 38, '2025-03-31', 1, 'ISSUING'),
(153, 39, '2025-03-10', 1, 'ISSUING'),
(154, 39, '2025-03-31', 3, 'ISSUING'),
(155, 40, '2025-03-10', 1, 'ISSUING'),
(156, 40, '2025-03-31', 3, 'ISSUING'),
(157, 41, '2025-03-03', 6, 'ISSUING'),
(158, 41, '2025-03-10', 12, 'ISSUING'),
(159, 41, '2025-03-24', 12, 'ISSUING'),
(160, 41, '2025-03-31', 6, 'ISSUING'),
(161, 6, '2025-04-22', 2, 'ISSUING'),
(162, 7, '2025-04-22', 2, 'ISSUING'),
(163, 8, '2025-04-22', 10, 'ISSUING'),
(164, 9, '2025-04-22', 10, 'ISSUING'),
(165, 10, '2025-04-22', 14, 'ISSUING'),
(166, 14, '2025-04-22', 1, 'ISSUING'),
(167, 19, '2025-04-22', 1, 'ISSUING'),
(168, 22, '2025-04-22', 1, 'ISSUING'),
(169, 23, '2025-04-22', 3, 'ISSUING'),
(170, 25, '2025-04-22', 4, 'ISSUING'),
(171, 32, '2025-04-22', 3, 'ISSUING'),
(172, 33, '2025-04-22', 3, 'ISSUING'),
(173, 34, '2025-04-22', 3, 'ISSUING'),
(174, 35, '2025-04-22', 3, 'ISSUING');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `asset`
--
ALTER TABLE `asset`
  ADD PRIMARY KEY (`asset_id`);

--
-- Indexes for table `expenditure`
--
ALTER TABLE `expenditure`
  ADD PRIMARY KEY (`expenditure_id`),
  ADD KEY `asset_id` (`asset_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `asset`
--
ALTER TABLE `asset`
  MODIFY `asset_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=42;

--
-- AUTO_INCREMENT for table `expenditure`
--
ALTER TABLE `expenditure`
  MODIFY `expenditure_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=175;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `expenditure`
--
ALTER TABLE `expenditure`
  ADD CONSTRAINT `expenditure_ibfk_1` FOREIGN KEY (`asset_id`) REFERENCES `asset` (`asset_id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
