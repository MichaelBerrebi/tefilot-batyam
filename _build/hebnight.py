# Hebrew-date helper: the Hebrew date changes at sunset (not at a fixed hour).
import datetime, math

def sunset(d, lat=32.017, lon=34.75, alt=-0.833, rise=False):
    """Local (machine time zone) naive datetime of sunset (or sunrise with rise=True) on date d - NOAA algorithm, same as the site's JS."""
    R = math.pi / 180
    J0 = (datetime.datetime(d.year, d.month, d.day, tzinfo=datetime.timezone.utc).timestamp()) / 86400 + 2440587.5
    t = 12.0
    for _ in range(3):
        T = (J0 + t / 24 - 2451545) / 36525
        L0 = (280.46646 + T * (36000.76983 + 0.0003032 * T)) % 360
        M = 357.52911 + T * (35999.05029 - 0.0001537 * T); Mr = M * R
        e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
        C = math.sin(Mr) * (1.914602 - T * (0.004817 + 0.000014 * T)) + math.sin(2 * Mr) * (0.019993 - 0.000101 * T) + math.sin(3 * Mr) * 0.000289
        om = 125.04 - 1934.136 * T; lam = L0 + C - 0.00569 - 0.00478 * math.sin(om * R)
        eps = 23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60 + 0.00256 * math.cos(om * R)
        dec = math.asin(math.sin(eps * R) * math.sin(lam * R)); yy = math.tan(eps * R / 2) ** 2; L = L0 * R
        E = 4 / R * (yy * math.sin(2 * L) - 2 * e * math.sin(Mr) + 4 * e * yy * math.sin(Mr) * math.cos(2 * L) - 0.5 * yy * yy * math.sin(4 * L) - 1.25 * e * e * math.sin(2 * Mr))
        H = math.acos((math.sin(alt * R) - math.sin(lat * R) * math.sin(dec)) / (math.cos(lat * R) * math.cos(dec))) / R
        t = (720 - 4 * lon - E + (-4 * H if rise else 4 * H)) / 60
    utc = datetime.datetime(d.year, d.month, d.day, tzinfo=datetime.timezone.utc) + datetime.timedelta(hours=t)
    return utc.astimezone().replace(tzinfo=None)

def after_sunset(now=None):
    now = now or datetime.datetime.now()
    return now >= sunset(now.date())

def zmanim(d):
    """Day zmanim for date d, same method as the minyan page (sunrise/sunset at -1.2 deg, GRA hours netz-shkia, MGA 72 zmaniyot)."""
    r, s = sunset(d, alt=-1.2, rise=True), sunset(d, alt=-1.2)
    sh = (s - r) / 12; chz = r + (s - r) / 2; tz = s + sh * 13.5 / 60
    return {'alot': r - sh * 1.2, 'netz': sunset(d, alt=0.3, rise=True), 'shmaMGA': r + sh * 2.4, 'shmaGRA': r + sh * 3, 'tefMGA': r + sh * 3.6, 'tefGRA': r + sh * 4,
            'chatzot': chz, 'gedola': chz + max(datetime.timedelta(minutes=30), sh / 2), 'ketana': r + sh * 9.5, 'plag': tz - sh * 1.25, 'shkia': s}
