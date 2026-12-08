module arithmetic_probe;
import std.stdio : File, writeln;
import std.string : split;
import std.conv : to;
import std.exception : enforce;
size_t productionRounding(size_t logicalLength, size_t chunkSize, size_t maximumSize) @safe pure nothrow {
        size_t reservation = logicalLength;
        const remainder = reservation % chunkSize;
        if (remainder)
        {
            const padding = chunkSize - remainder;
            reservation += padding > maximumSize - reservation
                ? maximumSize - reservation : padding;
        }
    return reservation;
}
void main(string[] args) {
    size_t count;
    foreach(line; File(args[1]).byLine()) {
        auto p = line.split();
        auto n = p[0].to!size_t, c = p[1].to!size_t, m = p[2].to!size_t, expected = p[3].to!size_t;
        enforce(productionRounding(n,c,m) == expected, "rounding mismatch");
        ++count;
    }
    writeln("PASS exact production rounding block against independent Python arbitrary-precision oracle; cases=",count);
}
