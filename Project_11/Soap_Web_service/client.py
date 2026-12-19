
# کلاینت سرویس محاسبه محیط مثلث جغرافیایی

from pysimplesoap.client import SoapClient

# اتصال به سرویس SOAP از طریق Nginx
client = SoapClient(
    wsdl='http://127.0.0.1:83/',
    location='http://127.0.0.1:83/'
)

print("GeoPoint - Triangle Perimeter Calculator")
print("----------------------------------------")

# دریافت شناسه سه نقطه از کاربر
point_a = int(input("Enter first point ID: "))
point_b = int(input("Enter second point ID: "))
point_c = int(input("Enter third point ID: "))

# درخواست محاسبه محیط از سرور
result = client.GetPerimeter(
    point_a=point_a,
    point_b=point_b,
    point_c=point_c
)

# نمایش نتیجه
perimeter = result['perimeter']

if perimeter > 0:
    print("\nTriangle Perimeter:")
    print(f"{perimeter:,.2f} meters")
    print(f"{perimeter / 1000:,.3f} kilometers")
else:
    print("Error: Invalid point ID.")
