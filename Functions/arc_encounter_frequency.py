import numpy as np
from popcorn.signal.wave import wave_number, om2freq

def arc_encounter_frequency(omega,v,mue):

    mue = np.deg2rad(mue)

    f = om2freq(omega)
    
    k = wave_number(f)
    
    result = np.abs(omega + k*v*np.cos(mue))
    
    # Ensure scalar output if all inputs were scalars
    if np.isscalar(omega) and np.isscalar(v) and np.isscalar(mue):
        return result.item()
    return result