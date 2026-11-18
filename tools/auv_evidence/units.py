"""Small explicit conversions; unknown units/frames are rejected."""
import math


def convert(value,source,target):
    factors={('mW','W'):.001,('mV','V'):.001,('mA','A'):.001,
             ('mC','degC'):.001,('deg','rad'):math.pi/180,('T','nT'):1e9}
    if source==target:
        return value
    try:
        factor=factors[(source,target)]
    except KeyError as exc:
        raise ValueError(f'unknown conversion {source}->{target}') from exc
    return value*factor


def rotate_free_vector(vector,source,target,*,transform_version):
    if not transform_version or len(vector)!=3:
        raise ValueError('verified transform version and 3-vector required')
    x,y,z=vector
    if source=='ENU' and target=='NED' or source=='NED' and target=='ENU':
        return y,x,-z
    if source=='FLU' and target=='FRD' or source=='FRD' and target=='FLU':
        return x,-y,-z
    raise ValueError('unknown frame transform; positions also require an origin/lever arm')
