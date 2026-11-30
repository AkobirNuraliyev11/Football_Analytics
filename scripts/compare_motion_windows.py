"""Check whole-window motion consistency on reviewed experimental inputs."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from football_intelligence.motion_review import compare

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('tracks','review','output'):parser.add_argument(name,type=Path)
    args=parser.parse_args();result=compare(args.tracks,args.review)
    with args.output.open('x') as stream:json.dump(result,stream,indent=2,allow_nan=False)
    print(json.dumps(result['window_decisions']))
