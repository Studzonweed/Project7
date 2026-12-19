
from django.shortcuts import render
from WAPI.models import GeoPoint
from django.http import JsonResponse, HttpResponse
from geographiclib.geodesic import Geodesic
import math


# جستجوی نقطه بر اساس شناسه
def getbyID(id):
    result = GeoPoint(-1, 0, 0)

    point1 = GeoPoint(1, 51.1, 35.5)
    point2 = GeoPoint(2, 52.3, 34.3)
    point3 = GeoPoint(3, 53.2, 32.3)
    point4 = GeoPoint(4, 49.9, 35.7)

    Points = [point1, point2, point3, point4]

    for pt in Points:
        if pt.ID == id:
            result = pt

    return result


# دریافت اطلاعات نقطه بر اساس شناسه
def GetPointByID(request, id):
    point = getbyID(id)

    data = {
        'ID': point.ID,
        'X': point.X,
        'Y': point.Y
    }

    return JsonResponse(data)


# محاسبه فاصله دو نقطه بر اساس WGS84
def GetDistance(request, x, y, id):
    point = getbyID(id)

    distance = Geodesic.WGS84.Inverse(
        point.Y, point.X,
        y, x
    )['s12']

    return HttpResponse(distance)


# محاسبه محیط مثلث بر اساس مختصات سه نقطه
def GetPerimeter(request, x1, y1, x2, y2, x3, y3):

    # تبدیل مختصات دریافتی از URL به عدد اعشاری
    x1 = float(x1)
    y1 = float(y1)
    x2 = float(x2)
    y2 = float(y2)
    x3 = float(x3)
    y3 = float(y3)

    # محاسبه فاصله ضلع AB
    AB = Geodesic.WGS84.Inverse(
        y1, x1, y2, x2
    )['s12']

    # محاسبه فاصله ضلع BC
    BC = Geodesic.WGS84.Inverse(
        y2, x2, y3, x3
    )['s12']

    # محاسبه فاصله ضلع CA
    CA = Geodesic.WGS84.Inverse(
        y3, x3, y1, x1
    )['s12']

    # محاسبه محیط مثلث
    perimeter = AB + BC + CA

    data = {
        'AB': round(AB, 3),
        'BC': round(BC, 3),
        'CA': round(CA, 3),
        'Perimeter': round(perimeter, 3),
        'Unit': 'meters'
    }

    return JsonResponse(data)
