using Test
using Plots
using Plumbing

@testset "Plumbing" begin
    @testset "theme" begin
        @test physics_theme() isa NamedTuple
    end

    @testset "theme renders a figure" begin
        set_physics_theme!()
        p = plot(0:0.1:1, sin.(0:0.1:1); xlabel = "t (s)", ylabel = "x (m)")
        path = joinpath(mktempdir(), "test.png")
        savefig(p, path)
        @test isfile(path)
        @test filesize(path) > 0
        default(; size = (600, 400), dpi = 100)  # restore a plain default
    end

    @testset "field_arrows draws and colours" begin
        x = repeat(-1:1.0, 3); y = repeat(-1:1.0, inner = 3)
        p = field_arrows(x, y, -y, x; scale = 0.3, color = hypot.(x, y), colorbar_title = "|F|")
        @test p isa Plots.Plot
        @test field_arrows(x, y, -y, x; scale = 0.3) isa Plots.Plot
        path = joinpath(mktempdir(), "arrows.png")
        savefig(p, path)
        @test filesize(path) > 0
    end

    @testset "set_physics_theme! runs" begin
        @test set_physics_theme!() === nothing
        default(; size = (600, 400), dpi = 100)
    end

    @testset "video_html embeds the file" begin
        path = joinpath(mktempdir(), "t.mp4")
        write(path, UInt8[1, 2, 3])
        h = video_html(path; alt = "a \"b\"")
        @test occursin("data:video/mp4;base64,AQID", h.content)
        @test occursin("aria-label=\"a &quot;b&quot;\"", h.content)
        h2 = video_html(path; alt = "x < y & z")
        @test occursin("aria-label=\"x &lt; y &amp; z\"", h2.content)
        @test isfile(path)    # the helper leaves the file where it is
        @test_throws SystemError video_html(joinpath(mktempdir(), "missing.mp4"))
    end

    @testset "no numerics in Plumbing" begin
        src = read(joinpath(pkgdir(Plumbing), "src", "Plumbing.jl"), String)
        @test !occursin(r"euler|rk4|verlet|integrat"i, src)
    end
end
