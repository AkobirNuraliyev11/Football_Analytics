"""Conditional constant-velocity estimates from observed continuous positions.

The caller must establish identity, geometry and uninterrupted observations.
Localization radii are assumptions, not measured confidence intervals. This
module cannot validate camera calibration, scale, foot contact or real speed.
"""
import math

from .validation import finite


def fit_motion_window(samples, *, minimum_duration_s=.5):
    """Fit all samples, rejecting a line outside any supplied localization disk.

    samples contains (timestamp_s, x_m, y_m, radius_m). No points are filled,
    removed or interpolated. Each disk is conservatively enclosed by an axis
    aligned square. All sample pairs constrain velocity in each axis; the
    resulting rectangle encloses every constant velocity compatible with the
    disks. It is conditional on constant velocity and correct supplied radii.
    """
    finite('minimum_duration_s',minimum_duration_s,minimum=.001)
    if len(samples)<3:
        return {'status':'withheld','reason':'insufficient_samples'}
    previous=None
    for t,x,y,radius in samples:
        for name,value in [('timestamp',t),('x',x),('y',y),('radius',radius)]:
            finite(name,value,minimum=0 if name in {'timestamp','radius'} else None)
        if previous is not None and t<=previous:
            raise ValueError('Motion samples must strictly increase')
        previous=t
    duration=samples[-1][0]-samples[0][0]
    if duration+1e-9<minimum_duration_s:
        return {'status':'withheld','reason':'incomplete_window'}
    # Center relative times first, preserving precision late in long recordings.
    times=[s[0]-samples[0][0] for s in samples]
    mean_t=sum(times)/len(times)
    offsets=[t-mean_t for t in times]
    denominator=sum(t*t for t in offsets)
    weights=[t/denominator for t in offsets]
    mean_x=sum(s[1] for s in samples)/len(samples)
    mean_y=sum(s[2] for s in samples)/len(samples)
    vx=sum(w*(s[1]-mean_x) for w,s in zip(weights,samples))
    vy=sum(w*(s[2]-mean_y) for w,s in zip(weights,samples))
    residuals=[math.hypot(mean_x+vx*t-s[1],mean_y+vy*t-s[2])
               for t,s in zip(offsets,samples)]
    evidence={'sample_count':len(samples),'duration_s':duration,
              'max_residual_m':max(residuals),
              'max_disk_excess_m':max(v-s[3] for v,s in zip(residuals,samples))}
    if any(value>s[3]+1e-9 for value,s in zip(residuals,samples)):
        return dict(evidence,status='withheld',reason='inconsistent_motion_window')
    speed=math.hypot(vx,vy)*3.6
    components=[]
    for axis in (1,2):
        lower,upper=-math.inf,math.inf
        for i,a in enumerate(samples):
            for b in samples[i+1:]:
                dt=b[0]-a[0];delta=b[axis]-a[axis];radius=a[3]+b[3]
                lower=max(lower,(delta-radius)/dt)
                upper=min(upper,(delta+radius)/dt)
        components.append([lower,upper])
    low=math.hypot(*(max(lo,-hi,0.) for lo,hi in components))*3.6
    high=math.hypot(*(max(abs(lo),abs(hi)) for lo,hi in components))*3.6
    return dict(evidence,status='estimated',reason=None,speed_kmh=speed,
                speed_pixel_sensitivity_kmh=max(speed-low,high-speed),
                speed_pixel_range_kmh=[low,high],
                velocity_pixel_ranges_m_s=components,
                velocity_m_s=[vx,vy])
