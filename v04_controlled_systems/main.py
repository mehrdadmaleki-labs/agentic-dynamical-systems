import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from control import matrices, simulate, gains_for_poles


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kp',type=float,default=3.)
    p.add_argument('--kd',type=float,default=2.)
    p.add_argument('--damping',type=float,default=.5)
    p.add_argument('--error',type=float,default=.2)
    p.add_argument('--dt',type=float,default=.01)
    p.add_argument('--steps',type=int,default=1000)
    p.add_argument('--limit',type=float)
    p.add_argument('--poles',type=float,nargs=2)
    p.add_argument('--output',default='/output/control_comparison.png')
    a=p.parse_args()
    kp,kd=gains_for_poles(*a.poles,a.damping) if a.poles else (a.kp,a.kd)
    A,B=matrices(a.damping); K=np.array([[kp,kd]])
    t,free,_=simulate([a.error,0],a.damping,dt=a.dt,steps=a.steps)
    _,controlled,u=simulate([a.error,0],a.damping,kp,kd,a.dt,a.steps,a.limit)
    print('Gains:',kp,kd)
    print('Open-loop eigenvalues:',np.linalg.eigvals(A))
    print('Closed-loop eigenvalues:',np.linalg.eigvals(A-B@K))
    print('Controllability rank:',np.linalg.matrix_rank(np.column_stack([B,A@B])))
    print(f'Final uncontrolled error: {free[-1,0]:.8f} rad')
    print(f'Final controlled error: {controlled[-1,0]:.8f} rad')
    print(f'Peak applied torque: {max(abs(u)):.8f}')
    fig,ax=plt.subplots(3,1,figsize=(9,8),sharex=True,layout='constrained')
    for i,label in enumerate(['Angle error (rad)','Angular velocity']):
        ax[i].plot(t,free[:,i],label='Uncontrolled'); ax[i].plot(t,controlled[:,i],label='PD feedback')
        ax[i].axhline(0,linestyle=':',color='gray'); ax[i].set_ylabel(label); ax[i].legend(); ax[i].grid(alpha=.25)
    ax[2].plot(t,u,label='Applied torque'); ax[2].set_ylabel('Normalised torque'); ax[2].set_xlabel('Time'); ax[2].grid(alpha=.25)
    fig.suptitle('V04 | Stabilising the upright pendulum')
    path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True); fig.savefig(path,dpi=160); plt.close(fig)
    print('Saved',path)

if __name__=='__main__': main()
