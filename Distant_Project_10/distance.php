
<?php

// دریافت مختصات نقاط از طریق پارامترهای URL
$x1 = $_GET['x1'] ?? null;
$y1 = $_GET['y1'] ?? null;
$x2 = $_GET['x2'] ?? null;
$y2 = $_GET['y2'] ?? null;

// بررسی کامل بودن و عددی بودن مختصات
if (
    $x1 === null || $y1 === null ||
    $x2 === null || $y2 === null ||
    !is_numeric($x1) || !is_numeric($y1) ||
    !is_numeric($x2) || !is_numeric($y2)
) {
    echo "Error: Please provide four valid coordinates.";
    exit;
}

// تبدیل مختصات به اعداد اعشاری
$x1 = (float) $x1;
$y1 = (float) $y1;
$x2 = (float) $x2;
$y2 = (float) $y2;

// محاسبه فاصله اقلیدسی دو نقطه
$distance = sqrt(
    pow($x2 - $x1, 2) +
    pow($y2 - $y1, 2)
);

// نمایش فاصله محاسبه شده
echo "Distance between the two points: " . $distance;

?>
