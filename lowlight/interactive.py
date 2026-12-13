"""Desktop-only policy adapter. Academic algorithms and named operations stay frozen."""
import time
from evaluation import validate_output
from .algorithms import apply as frozen_apply
from .recommended import enhance,DEFAULT_STRENGTH

def apply(image,method,space=None,gamma=.5,clip=2,tiles=8,bilateral=False,strength=None):
    if method!='selected':
        if strength is not None:raise ValueError('Etki düzeyi yalnız önerilen yönteme aittir.')
        return frozen_apply(image,method,space,gamma,clip,tiles,bilateral)
    # Keep the former hidden space token for API compatibility. The new policy
    # reports its actual float-luma / common-RGB-gain model in returned metadata.
    if space not in (None,'lab'):raise ValueError('Önerilen yöntemin renk modeli otomatiktir.')
    started=time.perf_counter_ns()
    out,info=enhance(image,DEFAULT_STRENGTH if strength is None else strength,bilateral)
    elapsed=(time.perf_counter_ns()-started)/1e6
    validate_output(out,image.shape)
    info['color_model']='float BT.601 luma / common RGB gain'
    return out,info,elapsed
