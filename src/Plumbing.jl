"""
    Plumbing

Presentation helpers for the book. This module must contain NO numerical
algorithms: time-stepping schemes, force laws and collision updates are always written
out in the chapters so the reader can see them.
"""
module Plumbing

using Plots
using Base64: base64encode

export physics_theme, set_physics_theme!, field_arrows, video_html

"""
    physics_theme()

Shared figure style as a `NamedTuple` of `Plots.default` keywords: large text,
thick lines, a boxed frame without grid lines, and a colour-blind-friendly palette.
Figures are 700x440 at 200 dpi, so they stay sharp and readable when the page
scales them down.
"""
physics_theme() = (
    size = (700, 440),
    dpi = 200,
    framestyle = :box,
    grid = false,
    fontfamily = "sans-serif",
    guidefontsize = 13,
    tickfontsize = 11,
    legendfontsize = 11,
    titlefontsize = 13,
    colorbar_titlefontsize = 12,
    linewidth = 2.5,
    markersize = 5,
    markerstrokewidth = 0.5,
    palette = [:royalblue, :darkorange, :seagreen, :crimson, :purple],
    legend = :best,
    background_color_legend = RGBA(1, 1, 1, 0.85),
    foreground_color_legend = nothing,
    left_margin = 4Plots.mm,
    bottom_margin = 4Plots.mm,
    right_margin = 4Plots.mm,
    top_margin = 2Plots.mm,
)

"""
    set_physics_theme!()

Make [`physics_theme`](@ref) the default for every plot. Call once at the top of a chapter.
"""
function set_physics_theme!()
    default(; physics_theme()...)
    return nothing
end

"""
    field_arrows(x, y, u, v; scale = 1, color = nothing, clims = nothing,
                 cmap = :viridis, colorbar_title = "", kwargs...)

Draw the vector field with components `u`, `v` at the points `x`, `y` (equal-length
vectors, or matrices that are flattened) as arrows from `(x, y)` to
`(x + scale*u, y + scale*v)` with proper arrowheads. If `color` (one number per
arrow, such as a magnitude) is given, the arrows are coloured by it with a colour bar
titled `colorbar_title`; otherwise they are all `:black`. Other keywords go to the
underlying `plot`. Returns the plot, so `field_arrows(...)` can be the last
value in a cell and further series can be added with `plot!`.
Presentation only: `scale` and `color` are chosen by the caller.
"""
function field_arrows(x, y, u, v; scale = 1, color = nothing, clims = nothing,
                      cmap = :viridis, colorbar_title = "", kwargs...)
    xs, ys, us, vs = vec(x), vec(y), vec(u), vec(v)
    p = plot(; legend = false, right_margin = color === nothing ? 4Plots.mm : 14Plots.mm, kwargs...)
    if color === nothing
        for i in eachindex(xs)
            plot!(p, [xs[i], xs[i] + scale * us[i]], [ys[i], ys[i] + scale * vs[i]];
                  arrow = Plots.arrow(:closed, 0.18), color = :black, linewidth = 1.5, label = "")
        end
        return p
    end
    cs = vec(color)
    lo, hi = clims === nothing ? extrema(cs) : clims
    grad = cgrad(cmap)
    for i in eachindex(xs)
        t = hi == lo ? 0.5 : clamp((cs[i] - lo) / (hi - lo), 0, 1)
        plot!(p, [xs[i], xs[i] + scale * us[i]], [ys[i], ys[i] + scale * vs[i]];
              arrow = Plots.arrow(:closed, 0.18), color = grad[t], linewidth = 1.5, label = "")
    end
    # An invisible point carries the colour bar.
    scatter!(p, [xs[1]], [ys[1]]; marker_z = [lo], clims = (lo, hi), color = cmap,
             colorbar = true, colorbar_title = colorbar_title, label = "",
             markersize = 0, markerstrokewidth = 0, markeralpha = 0)
    return p
end

"""
    video_html(path; alt = "", width = 600)

Wrap the video file at `path` (an mp4 written by Plots' `mp4`) in a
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
