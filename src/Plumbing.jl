"""
    Plumbing

Presentation helpers for the book. This module must contain NO numerical
algorithms: time-stepping schemes, force laws and collision updates are always written
out in the chapters so the reader can see them.
"""
module Plumbing

using CairoMakie
using Base64: base64encode

export physics_theme, set_physics_theme!, video_html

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

"""
    video_html(path; alt = "", width = 600)

Wrap the video file at `path` (an mp4 written by Makie's `record`) in a
`<video>` element whose bytes are embedded as a base64 data URI, so the page or
notebook needs no separate file. `alt` becomes the element's `aria-label`.
Returns an `HTML` object, which is displayed inline when it is the last value
of a cell. The helper leaves the file where it is: it creates and deletes no
temporary files. Presentation only: no physics.
"""
function video_html(path; alt = "", width = 600)
    data = base64encode(read(path))
    label = replace(alt, "&" => "&amp;", "\"" => "&quot;", "<" => "&lt;")
    return HTML("""<video controls loop muted playsinline preload="metadata" \
                   style="width:100%;max-width:$(width)px" aria-label="$label">\
                   <source src="data:video/mp4;base64,$data" type="video/mp4"></video>""")
end

end # module
