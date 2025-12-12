import argparse
from simulation import Simulation

def main():
    parser = argparse.ArgumentParser(description="MAS Traffic Light Simulation")
    parser.add_argument('--mode', type=str, default='ROTARY', choices=['ROTARY', 'MAS'],
                        help='Simulation mode: ROTARY (Standard) or MAS (Flowchart/Pedestrian)')
    
    args = parser.parse_args()
    
    print(f"Starting simulation in {args.mode} mode...")
    print("Press SPACE to request pedestrian crossing (in MAS mode).")
    
    sim = Simulation(mode=args.mode)
    sim.run()

if __name__ == "__main__":
    main()
