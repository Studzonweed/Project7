
# کتابخانه های مورد نیاز
from pysimplesoap.server import SoapDispatcher, SOAPHandler
from http.server import HTTPServer
from geographiclib.geodesic import Geodesic


# ایجاد سرویس SOAP
dispatcher = SoapDispatcher(
    name='GeoPointService',
    location='http://127.0.0.1:8000/',
    action='http://127.0.0.1:8000/',
    namespace='http://example.com/geopoint.wsdl',
    trace=True,
    ns=True
)


# تعریف چهار نقطه جغرافیایی
# X: طول جغرافیایی (Longitude)
# Y: عرض جغرافیایی (Latitude)

points = [
    {'ID': 1, 'X': 51.1, 'Y': 35.5},
    {'ID': 2, 'X': 52.3, 'Y': 34.3},
    {'ID': 3, 'X': 53.2, 'Y': 32.3},
    {'ID': 4, 'X': 49.9, 'Y': 35.7}
]


# پیدا کردن مختصات نقطه بر اساس شناسه
def get_by_id(point_id):

    for point in points:

        if point['ID'] == point_id:
            return point

    return None


# دریافت اطلاعات یک نقطه بر اساس شناسه
def GetPointbyID(point_id):

    point = get_by_id(point_id)

    if point is None:
        return {'ID': 0, 'X': 0.0, 'Y': 0.0}

    return point


# محاسبه فاصله واقعی دو نقطه بر اساس WGS84
def calculate_distance(point1, point2):

    result = Geodesic.WGS84.Inverse(
        point1['Y'],
        point1['X'],
        point2['Y'],
        point2['X']
    )

    return result['s12']


# محاسبه فاصله یک نقطه ورودی تا نقطه ذخیره شده
def GetDistance(x, y, point_id):

    point = get_by_id(point_id)

    if point is not None:

        result = Geodesic.WGS84.Inverse(
            y,
            x,
            point['Y'],
            point['X']
        )

        return {'distance': result['s12']}

    return {'distance': 0.0}


# محاسبه محیط مثلث با استفاده از سه شناسه نقطه
def GetPerimeter(point_a, point_b, point_c):

    # پیدا کردن مختصات سه نقطه
    A = get_by_id(point_a)
    B = get_by_id(point_b)
    C = get_by_id(point_c)

    # بررسی وجود هر سه نقطه
    if A is None or B is None or C is None:
        return {'perimeter': 0.0}

    # محاسبه طول سه ضلع
    AB = calculate_distance(A, B)
    BC = calculate_distance(B, C)
    CA = calculate_distance(C, A)

    # محاسبه محیط مثلث
    perimeter = AB + BC + CA

    return {'perimeter': perimeter}


# ثبت تابع دریافت اطلاعات نقطه در SOAP
dispatcher.register_function(
    name='GetPointbyID',
    fn=GetPointbyID,
    returns={'ID': int, 'X': float, 'Y': float},
    args={'point_id': int}
)


# ثبت تابع محاسبه فاصله در SOAP
dispatcher.register_function(
    name='GetDistance',
    fn=GetDistance,
    returns={'distance': float},
    args={
        'x': float,
        'y': float,
        'point_id': int
    }
)


# ثبت تابع محاسبه محیط مثلث در SOAP
dispatcher.register_function(
    name='GetPerimeter',
    fn=GetPerimeter,
    returns={'perimeter': float},
    args={
        'point_a': int,
        'point_b': int,
        'point_c': int
    }
)

print("Registered SOAP methods:", dispatcher.methods.keys())

# اجرای سرور SOAP
if __name__ == '__main__':

    httpd = HTTPServer(
        ('127.0.0.1', 8000),
        SOAPHandler
    )

    httpd.dispatcher = dispatcher

    print("GeoPoint SOAP Service is running...")
    print("Service URL: http://127.0.0.1:8000/")
    print("WSDL URL: http://127.0.0.1:8000/")

    httpd.serve_forever()
