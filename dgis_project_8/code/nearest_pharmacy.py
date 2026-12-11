
# ============================================================
# پروژه دانشگاهی: یافتن نزدیک‌ترین داروخانه
#
# قابلیت‌ها:
# ۱. خواندن اطلاعات داروخانه‌ها از فایل KML
# ۲. استخراج نام و مختصات جغرافیایی
# ۳. دریافت مختصات کاربر در سیستم WGS84
# ۴. محاسبه فاصله تا داروخانه‌ها با فرمول Haversine
# ۵. نمایش نزدیک‌ترین داروخانه در رابط گرافیکی
#
# اصول برنامه‌نویسی:
# - Clean Code
# - تفکیک مسئولیت‌ها
# - نام‌گذاری معنادار
# - مدیریت خطاها
# - حذف متغیرهای سراسری رابط گرافیکی
# ============================================================


# ------------------------------------------------------------
# ۱. وارد کردن کتابخانه‌های موردنیاز
# ------------------------------------------------------------

import math
import tkinter as tk
from tkinter import messagebox
import xml.etree.ElementTree as ET
from pathlib import Path

# ------------------------------------------------------------
# ۲. تنظیمات اولیه برنامه
# ------------------------------------------------------------
# مسیر پوشه اصلی پروژه
PROJECT_DIR = Path(__file__).resolve().parent.parent

# مسیر فایل اطلاعات داروخانه‌ها
PHARMACY_FILE_PATH = (
    PROJECT_DIR / "output" / "pharmacies_points.kml"
)

EARTH_RADIUS = 6371000

KML_NAMESPACE = {
    "kml": "http://www.opengis.net/kml/2.2"
}

# ------------------------------------------------------------
# ۳. بررسی وجود فایل اطلاعات داروخانه‌ها
# ------------------------------------------------------------

def check_pharmacy_file():
    """بررسی وجود فایل KML در مسیر تعیین‌شده."""

    if not PHARMACY_FILE_PATH.is_file():
        raise FileNotFoundError(
            f"فایل اطلاعات داروخانه‌ها پیدا نشد: {PHARMACY_FILE_PATH}"
        )

# ------------------------------------------------------------
# ۴. خواندن اطلاعات داروخانه‌ها از فایل KML
# ------------------------------------------------------------

def read_pharmacies():
    """استخراج نام و مختصات داروخانه‌ها از فایل KML."""

    tree = ET.parse(PHARMACY_FILE_PATH)
    root = tree.getroot()

    pharmacies = []

    placemarks = root.findall(
        ".//kml:Placemark",
        KML_NAMESPACE
    )

    for placemark in placemarks:

        name_element = placemark.find(
            "kml:name",
            KML_NAMESPACE
        )

        coordinates_element = placemark.find(
            ".//kml:Point/kml:coordinates",
            KML_NAMESPACE
        )

        if coordinates_element is None:
            continue

        if not coordinates_element.text:
            continue

        try:
            coordinate_text = coordinates_element.text.strip()
            coordinate_values = coordinate_text.split()[0].split(",")

            longitude = float(coordinate_values[0])
            latitude = float(coordinate_values[1])

        except (ValueError, IndexError):
            continue

        if not (-180 <= longitude <= 180):
            continue

        if not (-90 <= latitude <= 90):
            continue

        if name_element is not None and name_element.text:
            name = name_element.text.strip()
        else:
            name = "داروخانه بدون نام"

        pharmacy = {
            "name": name,
            "latitude": latitude,
            "longitude": longitude
        }

        pharmacies.append(pharmacy)

    return pharmacies


# ------------------------------------------------------------
# ۵. اعتبارسنجی مختصات جغرافیایی
# ------------------------------------------------------------

def validate_coordinates(latitude, longitude):
    """بررسی اعتبار مختصات واردشده در سیستم WGS84."""

    if not math.isfinite(latitude) or not math.isfinite(longitude):
        raise ValueError(
            "مختصات باید عدد معتبر و متناهی باشند."
        )

    if not (-90 <= latitude <= 90):
        raise ValueError(
            "عرض جغرافیایی باید بین ۹۰- و ۹۰+ باشد."
        )

    if not (-180 <= longitude <= 180):
        raise ValueError(
            "طول جغرافیایی باید بین ۱۸۰- و ۱۸۰+ باشد."
        )


# ------------------------------------------------------------
# ۶. محاسبه فاصله جغرافیایی با فرمول Haversine
# ------------------------------------------------------------

def calculate_distance(lat1, lon1, lat2, lon2):
    """محاسبه فاصله دو نقطه جغرافیایی بر حسب متر."""

    latitude1 = math.radians(lat1)
    longitude1 = math.radians(lon1)

    latitude2 = math.radians(lat2)
    longitude2 = math.radians(lon2)

    delta_latitude = latitude2 - latitude1
    delta_longitude = longitude2 - longitude1

    haversine_value = (
        math.sin(delta_latitude / 2) ** 2
        + math.cos(latitude1)
        * math.cos(latitude2)
        * math.sin(delta_longitude / 2) ** 2
    )

    # جلوگیری از خطای احتمالی محاسبات اعشاری
    haversine_value = max(0, min(1, haversine_value))

    central_angle = 2 * math.atan2(
        math.sqrt(haversine_value),
        math.sqrt(1 - haversine_value)
    )

    return EARTH_RADIUS * central_angle


# ------------------------------------------------------------
# ۷. پیدا کردن نزدیک‌ترین داروخانه
# ------------------------------------------------------------

def find_nearest_pharmacy(user_latitude, user_longitude, pharmacies):
    """یافتن داروخانه دارای کمترین فاصله تا نقطه کاربر."""

    nearest_pharmacy = None
    minimum_distance = float("inf")

    for pharmacy in pharmacies:

        distance = calculate_distance(
            user_latitude,
            user_longitude,
            pharmacy["latitude"],
            pharmacy["longitude"]
        )

        if distance < minimum_distance:
            minimum_distance = distance
            nearest_pharmacy = pharmacy

    return nearest_pharmacy, minimum_distance


# ------------------------------------------------------------
# ۸. ایجاد رابط گرافیکی برنامه
# ------------------------------------------------------------

def create_application(pharmacies):
    """ساخت پنجره اصلی و مدیریت رویدادهای رابط گرافیکی."""

    window = tk.Tk()

    window.title(" یافتن نزدیک‌ترین داروخانه")
    window.geometry("700x600")
    window.resizable(False, False)
    window.configure(bg="#F0F2F5")

    # --------------------------------------------------------
    # عنوان برنامه
    # --------------------------------------------------------

    title_label = tk.Label(
        window,
        text=" جستجوي يافتن نزديکترين داروخانه در بخشي از منطقه 2 تهران",
        font=("Tahoma", 16, "bold"),
        bg="#F0F2F5",
        fg="#17365D"
    )
    title_label.pack(pady=25)

    instruction_label = tk.Label(
        window,
        text="مختصات جغرافیایی خود را وارد کنید",
        font=("Tahoma", 11),
        bg="#F0F2F5"
    )
    instruction_label.pack(pady=10)

    # --------------------------------------------------------
    # دریافت عرض جغرافیایی
    # --------------------------------------------------------

    latitude_label = tk.Label(
        window,
        text="عرض جغرافیایی (Latitude):",
        font=("Tahoma", 10),
        bg="#F0F2F5"
    )
    latitude_label.pack(pady=5)

    latitude_entry = tk.Entry(
        window,
        font=("Arial", 12),
        justify="center",
        width=25
    )
    latitude_entry.pack(pady=5)

    # --------------------------------------------------------
    # دریافت طول جغرافیایی
    # --------------------------------------------------------

    longitude_label = tk.Label(
        window,
        text="طول جغرافیایی (Longitude):",
        font=("Tahoma", 10),
        bg="#F0F2F5"
    )
    longitude_label.pack(pady=5)

    longitude_entry = tk.Entry(
        window,
        font=("Arial", 12),
        justify="center",
        width=25
    )
    longitude_entry.pack(pady=5)

    coordinate_help = tk.Label(
        window,
        text="فرمت مختصات: درجه اعشاری (Decimal Degrees)",
        font=("Tahoma", 9),
        bg="#F0F2F5",
        fg="#666666"
    )
    coordinate_help.pack(pady=8)

    # --------------------------------------------------------
    # محل نمایش نتیجه جست‌وجو
    # --------------------------------------------------------

    result_label = tk.Label(
        window,
        text="نتیجه جست‌وجو در این قسمت نمایش داده می‌شود.",
        font=("Tahoma", 10),
        bg="white",
        fg="#333333",
        width=52,
        height=10,
        justify="center",
        wraplength=440,
        relief="groove"
    )
    result_label.pack(pady=10)

    # --------------------------------------------------------
    # تابع جست‌وجو
    # این تابع به ورودی‌ها و اجزای پنجره دسترسی محلی دارد.
    # --------------------------------------------------------

    def search_nearest_pharmacy():
        """دریافت مختصات کاربر و نمایش نزدیک‌ترین داروخانه."""

        try:
            latitude_text = latitude_entry.get().strip()
            longitude_text = longitude_entry.get().strip()

            if not latitude_text or not longitude_text:
                raise ValueError(
                    "لطفاً هر دو مختصات را وارد کنید."
                )

            user_latitude = float(latitude_text)
            user_longitude = float(longitude_text)

            validate_coordinates(
                user_latitude,
                user_longitude
            )

            nearest_pharmacy, distance = find_nearest_pharmacy(
                user_latitude,
                user_longitude,
                pharmacies
            )

            if nearest_pharmacy is None:
                raise ValueError(
                    "داروخانه‌ای برای جست‌وجو وجود ندارد."
                )

            result_text = (
                f"نزدیک‌ترین داروخانه:\n\n"
                f"نام: {nearest_pharmacy['name']}\n\n"
                f"عرض جغرافیایی: {nearest_pharmacy['latitude']}\n"
                f"طول جغرافیایی: {nearest_pharmacy['longitude']}\n\n"
                f"فاصله تا شما: {distance:.2f} متر"
            )

            result_label.config(
                text=result_text,
                fg="#00A86B"
            )

        except ValueError as error:
            messagebox.showerror(
                "خطای ورودی",
                str(error)
            )

    # --------------------------------------------------------
    # دکمه جست‌وجو
    # --------------------------------------------------------

    search_button = tk.Button(
        window,
        text="پیدا کردن نزدیک‌ترین داروخانه",
        font=("Tahoma", 11, "bold"),
        bg="#17365D",
        fg="white",
        activebackground="#285A8E",
        activeforeground="white",
        width=30,
        command=search_nearest_pharmacy
    )
    search_button.pack(pady=20)

    # --------------------------------------------------------
    # نمایش تعداد داروخانه‌ها
    # --------------------------------------------------------

    footer_label = tk.Label(
        window,
        text=f"تعداد داروخانه‌های موجود: {len(pharmacies)}",
        font=("Tahoma", 9),
        bg="#F0F2F5",
        fg="#555555"
    )
    footer_label.pack(pady=10)

    window.mainloop()


# ------------------------------------------------------------
# ۹. نقطه شروع اجرای برنامه
# ------------------------------------------------------------

def main():
    """مدیریت مراحل اولیه و اجرای برنامه."""

    check_pharmacy_file()

    pharmacies = read_pharmacies()

    if not pharmacies:
        raise ValueError(
            "هیچ داروخانه معتبری در فایل KML پیدا نشد."
        )

    print(
        f"تعداد داروخانه‌های بارگذاری‌شده: {len(pharmacies)}"
    )

    create_application(pharmacies)


if __name__ == "__main__":

    try:
        main()

    except (OSError, ET.ParseError, ValueError) as error:
        print(f"خطا در اجرای برنامه: {error}")
