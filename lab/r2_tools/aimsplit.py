"""Body-frame split of our aim error: el = target above (+) / below (-) the nose, az = right (+) / left (-), deg.
Used by approbe-style scans (user "Probe the 4 deg plateau", 11-18). T = lon|lat|alt(m)|roll|pitch|yaw (deg)."""
import math


def ned(Ta, Tb):
    """target b relative to a in local NED (ft)."""
    lon0, lat0 = math.radians(float(Ta[0])), math.radians(float(Ta[1]))
    dn = (math.radians(float(Tb[1])) - lat0) * 6371000.0
    de = (math.radians(float(Tb[0])) - lon0) * 6371000.0 * math.cos(lat0)
    dd = -(float(Tb[2]) - float(Ta[2]))
    return dn * 3.28084, de * 3.28084, dd * 3.28084


def split(Ta, Tb):
    n, e, d = ned(Ta, Tb)
    phi, th, psi = (math.radians(float(x)) for x in Ta[3:6])
    # NED -> body (3-2-1)
    cps, sps, cth, sth, cph, sph = math.cos(psi), math.sin(psi), math.cos(th), math.sin(th), math.cos(phi), math.sin(phi)
    x = cth * cps * n + cth * sps * e - sth * d
    y = (sph * sth * cps - cph * sps) * n + (sph * sth * sps + cph * cps) * e + sph * cth * d
    z = (cph * sth * cps + sph * sps) * n + (cph * sth * sps - sph * cps) * e + cph * cth * d
    el = math.degrees(math.atan2(-z, x)); az = math.degrees(math.atan2(y, x))
    ata = math.degrees(math.acos(max(-1, min(1, x / math.sqrt(x * x + y * y + z * z)))))
    return el, az, ata
