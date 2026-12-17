using Test
using CairoMakie
using Plumbing

@testset "Plumbing" begin
    @testset "theme" begin
        @test physics_theme() isa Makie.Attributes
    end

    @testset "theme renders a figure" begin
        fig = with_theme(physics_theme()) do
            f = Figure()
            ax = Axis(f[1, 1]; xlabel = "t (s)", ylabel = "x (m)")
            lines!(ax, 0:0.1:1, sin.(0:0.1:1))
            f
        end
        path = joinpath(mktempdir(), "test.png")
        save(path, fig)
        @test isfile(path)
        @test filesize(path) > 0
    end

    @testset "set_physics_theme! runs" begin
        @test set_physics_theme!() === nothing
        set_theme!()  # restore defaults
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
