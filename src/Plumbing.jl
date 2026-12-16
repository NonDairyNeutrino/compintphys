"""
    Plumbing

Presentation helpers for the book. This module must contain NO numerical
algorithms: time-stepping schemes, force laws and collision updates are always written
out in the chapters so the reader can see them.
"""
module Plumbing

using CairoMakie

export physics_theme, set_physics_theme!

"""
    physics_theme()

Shared figure style: clean axes, thicker lines, a colour-blind-friendly palette.
"""
physics_theme() = Theme(
    fontsize = 14,
    size = (640, 400),
    palette = (color = [:royalblue, :darkorange, :seagreen, :crimson, :purple],),
    Axis = (xgridvisible = false, ygridvisible = false),
    Lines = (linewidth = 2.5,),
)

"""
    set_physics_theme!()

Activate [`physics_theme`](@ref) globally. Call once at the top of a chapter.
"""
function set_physics_theme!()
    set_theme!(physics_theme())
    return nothing
end

end # module
