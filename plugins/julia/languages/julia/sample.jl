# Points and distances on a plane.
module Geometry

export Point, distance

const ORIGIN_NAME = "origin"

struct Point{T<:Real}
    x::T
    y::T
end

abstract type Shape end

distance(a::Point, b::Point) = sqrt((a.x - b.x)^2 + (a.y - b.y)^2)

function path_length(points::Vector{<:Point})
    total = 0.0
    for i in 2:length(points)
        total += distance(points[i - 1], points[i])
    end
    return total
end

macro shout(text)
    return uppercase(string(text))
end

#= A quick check
   of the module. =#
if path_length([Point(0, 0), Point(3, 4)]) > 4
    println("far from the $ORIGIN_NAME")
end

end
