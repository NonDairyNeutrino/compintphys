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

    @testset "no numerics in Plumbing" begin
        src = read(joinpath(pkgdir(Plumbing), "src", "Plumbing.jl"), String)
        @test !occursin(r"euler|rk4|verlet|integrat"i, src)
    end
end
