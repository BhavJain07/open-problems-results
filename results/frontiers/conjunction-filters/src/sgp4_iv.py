"""Rigorous interval-arithmetic evaluation of near-Earth SGP4 (WGS-72).

This is a line-by-line port of the near-Earth branch of Vallado's reference
SGP4 (sgp4init/initl/sgp4 as distributed in the `sgp4` Python package,
propagation.py), evaluated in mpmath interval arithmetic (outward rounding).

Model definition ("real SGP4"):
  * all TLE fields are read as exact decimals; WGS-72 constants are the exact
    decimals mu = 398600.8, R = 6378.135, J2 = 0.001082616,
    J3 = -0.00000253881, J4 = -0.00000165597, and xke = 60/sqrt(R^3/mu);
  * 2/3 is exact; the double implementation's angle reductions (fmod) are
    omitted because only sines and cosines of the angles are used;
  * Kepler's equation is solved exactly; the root is enclosed by an interval
    Newton step (unique root, verified containment);
  * tsince is exact (TLE epochs are exact decimals).
The only branch decisions (isimp, perigee < 156 km, ecco > 1e-4, ...) are
checked to be decided unambiguously by the intervals; otherwise an exception
is raised.  Deep-space objects (period >= 225 min) are rejected.
"""
from fractions import Fraction
from mpmath import iv, mp

iv.prec = 120

ONE = iv.mpf(1)


def I(x):
    """Exact decimal string / Fraction / int -> tight interval."""
    if isinstance(x, Fraction):
        return iv.mpf(x.numerator) / iv.mpf(x.denominator)
    if isinstance(x, str):
        return I(Fraction(x))
    return iv.mpf(x)


PI = iv.pi
TWOPI = 2 * PI
MU = I('398600.8')
RE = I('6378.135')
J2 = I('0.001082616')
J3 = I('-0.00000253881')
J4 = I('-0.00000165597')
J3OJ2 = J3 / J2
XKE = 60 / iv.sqrt(RE ** 3 / MU)
X2O3 = I(Fraction(2, 3))


def lt(a, b):
    """Decide a < b for intervals; raise if undecided."""
    a = a if hasattr(a, 'a') else iv.mpf(a)
    b = b if hasattr(b, 'a') else iv.mpf(b)
    if a.b < b.a:
        return True
    if a.a >= b.b:
        return False
    raise ValueError('undecided comparison')


def pow23(x):
    return iv.exp(X2O3 * iv.log(x))


def parse_tle(l1, l2):
    """Exact TLE fields (Fractions), following sgp4.io.twoline2rv columns."""
    def bstar_field(s):
        s = s.strip()
        sign = -1 if s[0] == '-' else 1
        s = s.lstrip('+-')
        mant, ex = s[:-2], s[-2:]
        return sign * Fraction('0.' + mant.strip()) * Fraction(10) ** int(ex)
    f = {}
    f['bstar'] = bstar_field(l1[53:61])
    f['incl_deg'] = Fraction(l2[8:16].strip())
    f['node_deg'] = Fraction(l2[17:25].strip())
    f['ecco'] = Fraction('0.' + l2[26:33].strip())
    f['argp_deg'] = Fraction(l2[34:42].strip())
    f['mo_deg'] = Fraction(l2[43:51].strip())
    f['n_revday'] = Fraction(l2[52:63].strip())
    return f


class SatIV:
    """sgp4init (near-Earth branch) in interval arithmetic."""

    def __init__(self, l1, l2):
        f = parse_tle(l1, l2)
        self.fields = f
        deg = PI / 180
        xpdotp = 1440 / TWOPI
        self.bstar = I(f['bstar'])
        self.ecco = I(f['ecco'])
        self.inclo = I(f['incl_deg']) * deg
        self.nodeo = I(f['node_deg']) * deg
        self.argpo = I(f['argp_deg']) * deg
        self.mo = I(f['mo_deg']) * deg
        self.no_kozai = I(f['n_revday']) / xpdotp
        ecco, inclo = self.ecco, self.inclo
        ss = 78 / RE + 1
        qzms2t = ((120 - 78) / RE) ** 4
        # initl
        eccsq = ecco * ecco
        omeosq = 1 - eccsq
        rteosq = iv.sqrt(omeosq)
        cosio = iv.cos(inclo)
        cosio2 = cosio * cosio
        ak = pow23(XKE / self.no_kozai)
        d1 = I('0.75') * J2 * (3 * cosio2 - 1) / (rteosq * omeosq)
        del_ = d1 / (ak * ak)
        adel = ak * (1 - del_ * del_ - del_ * (ONE / 3 + 134 * del_ * del_ / 81))
        del_ = d1 / (adel * adel)
        no = self.no_kozai / (1 + del_)
        ao = pow23(XKE / no)
        sinio = iv.sin(inclo)
        po = ao * omeosq
        con42 = 1 - 5 * cosio2
        con41 = -con42 - cosio2 - cosio2
        posq = po * po
        rp = ao * (1 - ecco)
        self.no_unkozai = no
        self.ao = ao
        self.con41 = con41
        if not lt(TWOPI / no, 225):
            raise ValueError('deep-space object: not supported')
        self.isimp = 1 if lt(rp, 220 / RE + 1) else 0
        sfour = ss
        qzms24 = qzms2t
        perige = (rp - 1) * RE
        if lt(perige, 156):
            sfour = perige - 78
            if lt(perige, 98):
                sfour = I(20)
            qzms24 = ((120 - sfour) / RE) ** 4
            sfour = sfour / RE + 1
        pinvsq = 1 / posq
        tsi = 1 / (ao - sfour)
        eta = ao * ecco * tsi
        etasq = eta * eta
        eeta = ecco * eta
        psisq = abs(1 - etasq)
        coef = qzms24 * tsi ** 4
        coef1 = coef / (psisq ** 3 * iv.sqrt(psisq))
        cc2 = coef1 * no * (ao * (1 + I('1.5') * etasq + eeta * (4 + etasq)) +
                            I('0.375') * J2 * tsi / psisq * con41 *
                            (8 + 3 * etasq * (8 + etasq)))
        self.cc1 = self.bstar * cc2
        cc3 = iv.mpf(0)
        big_e = f['ecco'] > Fraction(1, 10000)   # exact TLE decimal, as in the double code
        if big_e:
            cc3 = -2 * coef * tsi * J3OJ2 * no * sinio / ecco
        self.x1mth2 = 1 - cosio2
        self.cc4 = 2 * no * coef1 * ao * omeosq * (
            eta * (2 + I('0.5') * etasq) + ecco * (I('0.5') + 2 * etasq) -
            J2 * tsi / (ao * psisq) * (
                -3 * con41 * (1 - 2 * eeta + etasq * (I('1.5') - I('0.5') * eeta)) +
                I('0.75') * self.x1mth2 * (2 * etasq - eeta * (1 + etasq)) * iv.cos(2 * self.argpo)))
        self.cc5 = 2 * coef1 * ao * omeosq * (1 + I('2.75') * (etasq + eeta) + eeta * etasq)
        cosio4 = cosio2 * cosio2
        temp1 = I('1.5') * J2 * pinvsq * no
        temp2 = I('0.5') * temp1 * J2 * pinvsq
        temp3 = I('-0.46875') * J4 * pinvsq * pinvsq * no
        self.mdot = no + I('0.5') * temp1 * rteosq * con41 + I('0.0625') * temp2 * rteosq * (
            13 - 78 * cosio2 + 137 * cosio4)
        self.argpdot = (I('-0.5') * temp1 * con42 + I('0.0625') * temp2 *
                        (7 - 114 * cosio2 + 395 * cosio4) +
                        temp3 * (3 - 36 * cosio2 + 49 * cosio4))
        xhdot1 = -temp1 * cosio
        self.nodedot = xhdot1 + (I('0.5') * temp2 * (4 - 19 * cosio2) +
                                 2 * temp3 * (3 - 7 * cosio2)) * cosio
        self.omgcof = self.bstar * cc3 * iv.cos(self.argpo)
        self.xmcof = iv.mpf(0)
        if big_e:
            self.xmcof = -X2O3 * coef * self.bstar / eeta
        self.nodecf = I('3.5') * omeosq * xhdot1 * self.cc1
        self.t2cof = I('1.5') * self.cc1
        if not lt(abs(cosio + 1), I('1.5e-12')):
            self.xlcof = I('-0.25') * J3OJ2 * sinio * (3 + 5 * cosio) / (1 + cosio)
        else:
            self.xlcof = I('-0.25') * J3OJ2 * sinio * (3 + 5 * cosio) / I('1.5e-12')
        self.aycof = I('-0.5') * J3OJ2 * sinio
        self.eta = eta
        self.delmo = (1 + eta * iv.cos(self.mo)) ** 3
        self.sinmao = iv.sin(self.mo)
        self.x7thm1 = 7 * cosio2 - 1
        self.d2 = self.d3 = self.d4 = iv.mpf(0)
        self.t3cof = self.t4cof = self.t5cof = iv.mpf(0)
        if self.isimp != 1:
            cc1sq = self.cc1 * self.cc1
            self.d2 = 4 * ao * tsi * cc1sq
            temp = self.d2 * tsi * self.cc1 / 3
            self.d3 = (17 * ao + sfour) * temp
            self.d4 = I('0.5') * temp * ao * tsi * (221 * ao + 31 * sfour) * self.cc1
            self.t3cof = self.d2 + 2 * cc1sq
            self.t4cof = I('0.25') * (3 * self.d3 + self.cc1 * (12 * self.d2 + 10 * cc1sq))
            self.t5cof = I('0.2') * (3 * self.d4 + 12 * self.cc1 * self.d3 +
                                     6 * self.d2 * self.d2 + 15 * cc1sq * (2 * self.d2 + cc1sq))
        self.sinio, self.cosio = sinio, cosio

    # ------------------------------------------------------------------
    def mean_state(self, t):
        """Secular+drag mean elements at tsince t (interval, minutes)."""
        t = t if hasattr(t, 'a') else I(t)
        xmdf = self.mo + self.mdot * t
        argpdf = self.argpo + self.argpdot * t
        nodedf = self.nodeo + self.nodedot * t
        argpm, mm = argpdf, xmdf
        t2 = t * t
        nodem = nodedf + self.nodecf * t2
        tempa = 1 - self.cc1 * t
        tempe = self.bstar * self.cc4 * t
        templ = self.t2cof * t2
        if self.isimp != 1:
            delomg = self.omgcof * t
            delm = self.xmcof * ((1 + self.eta * iv.cos(xmdf)) ** 3 - self.delmo)
            temp = delomg + delm
            mm = xmdf + temp
            argpm = argpdf - temp
            t3 = t2 * t
            t4 = t3 * t
            tempa = tempa - self.d2 * t2 - self.d3 * t3 - self.d4 * t4
            tempe = tempe + self.bstar * self.cc5 * (iv.sin(mm) - self.sinmao)
            templ = templ + self.t3cof * t3 + t4 * (self.t4cof + t * self.t5cof)
        nm = self.no_unkozai
        am = pow23(XKE / nm) * tempa * tempa
        nm = XKE / (am * iv.sqrt(am))
        em = self.ecco - tempe
        if not lt(em, 1) or lt(em, I('-0.001')):
            raise ValueError('SGP4 error 1 (mean eccentricity)')
        if lt(em, I('1e-6')):
            em = I('1e-6')
        mm = mm + self.no_unkozai * templ
        return dict(am=am, em=em, argpm=argpm, nodem=nodem, mm=mm, nm=nm, inclm=self.inclo)

    def position(self, t):
        """TEME position (km) at tsince t minutes, as interval 3-vector."""
        ms = self.mean_state(t)
        am, em, argpm, nodem, mm, nm = (ms[k] for k in ('am', 'em', 'argpm', 'nodem', 'mm', 'nm'))
        axnl = em * iv.cos(argpm)
        temp = 1 / (am * (1 - em * em))
        aynl = em * iv.sin(argpm) + temp * self.aycof
        xl = mm + argpm + nodem + temp * self.xlcof * axnl
        u = xl - nodem
        E = kepler_iv(u, axnl, aynl)
        sineo1, coseo1 = iv.sin(E), iv.cos(E)
        ecose = axnl * coseo1 + aynl * sineo1
        esine = axnl * sineo1 - aynl * coseo1
        el2 = axnl * axnl + aynl * aynl
        pl = am * (1 - el2)
        if not lt(0, pl):
            raise ValueError('SGP4 error 4')
        rl = am * (1 - ecose)
        betal = iv.sqrt(1 - el2)
        temp = esine / (1 + betal)
        sinu = am / rl * (sineo1 - aynl - axnl * temp)
        cosu = am / rl * (coseo1 - axnl + aynl * temp)
        sin2u = (cosu + cosu) * sinu
        cos2u = 1 - 2 * sinu * sinu
        temp = 1 / pl
        temp1 = I('0.5') * J2 * temp
        temp2 = temp1 * temp
        mrt = rl * (1 - I('1.5') * temp2 * betal * self.con41) + I('0.5') * temp1 * self.x1mth2 * cos2u
        # su = atan2(sinu,cosu) - 0.25*temp2*x7thm1*sin2u: use angle addition
        dsu = -I('0.25') * temp2 * self.x7thm1 * sin2u
        sinsu = sinu * iv.cos(dsu) + cosu * iv.sin(dsu)
        cossu = cosu * iv.cos(dsu) - sinu * iv.sin(dsu)
        xnode = nodem + I('1.5') * temp2 * self.cosio * sin2u
        xinc = self.inclo + I('1.5') * temp2 * self.cosio * self.sinio * cos2u
        snod, cnod = iv.sin(xnode), iv.cos(xnode)
        sini, cosi = iv.sin(xinc), iv.cos(xinc)
        xmx = -snod * cosi
        xmy = cnod * cosi
        ux = xmx * sinsu + cnod * cossu
        uy = xmy * sinsu + snod * cossu
        uz = sini * sinsu
        if not lt(1, mrt):
            raise ValueError('SGP4 error 6 (decayed)')
        mr = mrt * RE
        self.last_velocity = None
        rdotl = iv.sqrt(am) * esine / rl
        rvdotl = iv.sqrt(pl) / rl
        mvt = rdotl - nm * temp1 * self.x1mth2 * sin2u / XKE
        rvdot = rvdotl + nm * temp1 * (self.x1mth2 * cos2u + I('1.5') * self.con41) / XKE
        vx = xmx * cossu - cnod * sinsu
        vy = xmy * cossu - snod * sinsu
        vz = sini * cossu
        vk = RE * XKE / 60
        self.last_velocity = ((mvt * ux + rvdot * vx) * vk, (mvt * uy + rvdot * vy) * vk,
                              (mvt * uz + rvdot * vz) * vk)
        return (mr * ux, mr * uy, mr * uz), mrt


def kepler_iv(u, axnl, aynl):
    """Enclose the root E of  u - aynl cos E + axnl sin E - E = 0  (u may be an
    interval).  Uses a floating Newton guess and a verified interval Newton
    step around it."""
    mp.prec = 120
    um = mp.mpf(u.mid)
    ax, ay = mp.mpf(axnl.mid), mp.mpf(aynl.mid)
    E = um
    for _ in range(60):
        f = um - ay * mp.cos(E) + ax * mp.sin(E) - E
        fp = -1 + ay * mp.sin(E) + ax * mp.cos(E)
        dE = -f / fp
        if abs(dE) > 0.95:
            dE = 0.95 if dE > 0 else -0.95
        E = E + dE
        if abs(dE) < mp.mpf(2) ** -110:
            break
    rad = mp.mpf(u.delta) * 4 + mp.mpf(2) ** -90
    for _ in range(40):
        X = iv.mpf([E - rad, E + rad])
        Em = iv.mpf(E)
        fE = u - aynl * iv.cos(Em) + axnl * iv.sin(Em) - Em
        fpX = -1 + aynl * iv.sin(X) + axnl * iv.cos(X)
        if not lt(fpX, 0):
            raise ValueError('Kepler derivative not negative')
        N = Em - fE / fpX
        if N.a > X.a and N.b < X.b:
            return N
        rad = rad * 4
    raise ValueError('interval Newton failed')


def dist_iv(s1, s2, t1, t2):
    p1, _ = s1.position(t1)
    p2, _ = s2.position(t2)
    d2 = sum((a - b) ** 2 for a, b in zip(p1, p2))
    return iv.sqrt(d2)
