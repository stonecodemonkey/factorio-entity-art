-- Written by scripts/make_sheets.py
return {
  animation = {
    north = { layers = {
      { filename = "__entity-art-test__/graphics/hot-furnace-north.png", width = 212, height = 220, scale = 0.5, shift = {-0.015625, -0.15625}, repeat_count = 1 },
      { filename = "__entity-art-test__/graphics/hot-furnace-north-shadow.png", width = 238, height = 180, scale = 0.5, shift = {0.390625, 0}, repeat_count = 1, draw_as_shadow = true },
    } },
  },
  -- Shown while the machine works. If it burns fuel, also set light_flicker = { color = { 0, 0, 0 } } in its energy_source, or the game lights its whole body at night.
  working_visualisations = {
    { fadeout = true, effect = "flicker", animation =
      { filename = "__entity-art-test__/graphics/hot-furnace-fire.png", width = 60, height = 20, scale = 0.5, shift = {0, 0.296875}, frame_count = 16, line_length = 8, animation_speed = 0.33, draw_as_glow = true, blend_mode = "additive" } },
    { fadeout = true, effect = "flicker", animation =
      { filename = "__entity-art-test__/graphics/hot-furnace-glow.png", width = 186, height = 200, scale = 0.5, shift = {0, -0.25}, repeat_count = 16, draw_as_glow = true, blend_mode = "additive" } },
    { fadeout = true, effect = "flicker", animation =
      { filename = "__entity-art-test__/graphics/hot-furnace-ground-light.png", width = 384, height = 282, scale = 0.5, shift = {0, 0.5}, repeat_count = 16, draw_as_light = true, blend_mode = "additive" } },
  },
}
