CAPD=results/three-body-kam/ext/capd-src/build/bin/capd-config
CXXFLAGS=$(shell $(CAPD) --cflags)
LIBS=$(shell $(CAPD) --libs)
%: %.cpp
	nice -n 10 c++ $(CXXFLAGS) -o $@ $< $(LIBS)
