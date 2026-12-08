module independent_consumer;
import transport;
import std.stdio : writeln;
import std.exception : enforce;
import core.exception : OutOfMemoryError;

extern(C) void review_arm(size_t failAt) nothrow @nogc;
extern(C) size_t review_calls() nothrow @nogc;
extern(C) size_t review_bytes() nothrow @nogc;
extern(C) void review_disarm() nothrow @nogc;

size_t checks;
void check(bool condition, string message) @safe {
    ++checks;
    enforce(condition, message);
}
void observe(SegmentedByteBuffer b, const(ubyte)[] expected, size_t cap) @safe {
    check(b.length == expected.length, "length");
    check(b.capacity == cap, "retained reservation");
    check(b.capacity <= b.maximumBytes && b.length <= b.capacity, "bounds");
    auto chunks = b.chunks;
    check(b.chunkCount == chunks.length, "logical chunk count");
    size_t cursor;
    foreach(c; chunks) {
        check(c.length != 0, "empty logical chunk");
        check(c.length <= expected.length - cursor, "chunk excess");
        check(c == expected[cursor .. cursor + c.length], "ordered payload");
        cursor += c.length;
    }
    check(cursor == expected.length, "chunk completeness");
}
void tableCases() @safe {
    foreach(cs; 1 .. 10) foreach(maximum; 0 .. 25) {
        auto b = new SegmentedByteBuffer(cs, maximum);
        ubyte[] expected;
        size_t peak;
        uint state = cast(uint)(cs * 123 + maximum);
        foreach(step; 0 .. 160) {
            state = state * 1664525u + 1013904223u;
            if(step % 11 == 0) { b.reset(); expected = null; }
            else {
                size_t n = (state >> 16) % 12;
                size_t writeMax = step % 5 == 0 ? 2 : size_t.max;
                auto bytes = new ubyte[n];
                foreach(i, ref v; bytes) v = cast(ubyte)(i + step);
                bool fits = n <= writeMax && n <= maximum - expected.length;
                auto result = step % 2 == 0 ? b.append(bytes, WriteLimits(writeMax)) : b.write(bytes, WriteLimits(writeMax));
                check(result.hasValue == fits, "write status");
                if(fits) {
                    check(result.value.bytesWritten == n, "accepted count");
                    expected ~= bytes;
                } else {
                    check(result.error.kind == WriteError.limitExceeded, "limit failure kind");
                    check(result.error.bytesWritten == 0, "limit failure atomicity");
                }
            }
            if(expected.length > peak) peak = expected.length;
            size_t cap;
            while(cap < peak) { auto ticket = cs < maximum - cap ? cs : maximum - cap; cap += ticket; }
            observe(b, expected, cap);
        }
        b.reset(); b.reset(); observe(b, null, b.capacity);
    }
    auto tiny = new SegmentedByteBuffer(size_t.max, 1);
    check(tiny.append([42]).hasValue && tiny.capacity == 1, "huge segment small maximum");
    tiny.reset(); observe(tiny, null, 1);
    check(tiny.append([43,44]).error.kind == WriteError.limitExceeded, "huge segment rejection");
    bool threw;
    try { auto invalid = new SegmentedByteBuffer(0); } catch(Exception e) { threw = true; }
    check(threw, "zero segment constructor");
    writeln("PASS table cases: 225 configurations x 160 steps; checks=",checks);
}
void allocationCases() {
    auto b = new SegmentedByteBuffer(3,8);
    review_arm(0);
    auto full = b.append([1,2,3,4,5,6,7,8]);
    review_disarm();
    check(full.hasValue && review_calls()==3 && review_bytes()==8, "provider payload allocations 3+3+2");
    writeln("provider first full: allocation calls=",review_calls()," requested payload bytes=",review_bytes()," wrapper capacity=",b.capacity);
    b.reset();
    review_arm(0);
    auto first = b.append([9,8,7]);
    review_disarm();
    check(first.hasValue && review_calls()==0, "reuse no allocation");
    check(b.chunkCount==2 && b.chunks[0].length==2 && b.chunks[1].length==1, "partial final segment recycled first");
    observe(b,[9,8,7],8);
    foreach(i;0..80) {
        b.reset();
        review_arm(0);
        auto r = b.append([1,2,3,4,5,6,7,8]);
        review_disarm();
        check(r.hasValue && review_calls()==0, "repeated full reuse no allocation");
        observe(b,[1,2,3,4,5,6,7,8],8);
    }
    writeln("PASS provider full/partial recycle: 81 reuses without new payload allocation");
}
void faultCase() {
    auto b = new SegmentedByteBuffer(3,8);
    bool caught;
    review_arm(2);
    try { auto r = b.append([1,2,3,4,5]); }
    catch(OutOfMemoryError e) { caught = true; }
    review_disarm();
    check(caught && review_calls()==2 && review_bytes()==3, "injected second payload allocation failure");
    check(b.length==3 && b.chunks[0]==[1,2,3], "accepted prefix survives thrown allocation failure");
    writeln("OOM observation: caught=",caught," length=",b.length," capacity=",b.capacity," allocation calls=",review_calls()," successful payload bytes=",review_bytes());
    b.reset();
    writeln("OOM reset observation: length=",b.length," capacity=",b.capacity);
    auto r = b.append([9]);
    check(r.hasValue && b.capacity==3 && b.chunks[0]==[9], "post-OOM exploratory reuse");
}
void main(string[] args) {
    if(args.length>1 && args[1]=="fault") { faultCase(); return; }
    tableCases(); allocationCases(); writeln("PASS independent consumer; checks=",checks);
}
