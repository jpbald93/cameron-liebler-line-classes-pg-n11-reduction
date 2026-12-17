# q11-runner: exact certificates for four PG(4,11) configurations

Each run is one exact SoPlex solve on one core (about 20–60 minutes, about 1 GB of memory).
It writes `out/flags_r_L.json.gz`, which is re-checked independently before it is used.

## Setup (once per machine, about 15 minutes)

**macOS:**
```
brew install gmp boost cmake python
pip3 install highspy==1.16.0 python-flint numpy
```
**Linux:**
```
sudo apt install -y build-essential cmake libgmp-dev libboost-all-dev python3-pip
pip3 install highspy==1.16.0 python-flint numpy
```
**SoPlex 8.1.0 (both):**
```
git clone https://github.com/scipopt/soplex.git && cd soplex && git checkout v8.1.0
mkdir build && cd build && cmake .. -DCMAKE_BUILD_TYPE=Release -DGMP=on -DBOOST=on -DPAPILO=off && make -j4 soplex
export SOPLEX=$PWD/bin/soplex
```

## Run (one pair per core, so start two at once on each machine)

On the macOS host:
```
./run.sh 3,1134966 &
./run.sh 4,1121912 &
```
On the Linux host:
```
./run.sh 6,1183644 &
./run.sh 6,1349076 &
```
When a run finishes it prints `certificate` (or the reason it failed). Send back the `out/` folder (the
`flags_*.json.gz` files and `log.txt`).
