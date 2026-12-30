-- Written by scripts/make_sheets.py
return {
  animation = {
    north = { layers = {
      { filename = "__entity-art-test__/graphics/mixing-vat-north.png", width = 208, height = 232, scale = 0.5, shift = {0, 0.015625}, repeat_count = 12 },
      { filename = "__entity-art-test__/graphics/mixing-vat-stirrer.png", width = 124, height = 90, scale = 0.5, shift = {0, -0.703125}, frame_count = 12, line_length = 4 },
      { filename = "__entity-art-test__/graphics/mixing-vat-north-shadow.png", width = 234, height = 208, scale = 0.5, shift = {0.375, 0.1875}, repeat_count = 12, draw_as_shadow = true },
    } },
    east = { layers = {
      { filename = "__entity-art-test__/graphics/mixing-vat-east.png", width = 208, height = 216, scale = 0.5, shift = {0, -0.0625}, repeat_count = 12 },
      { filename = "__entity-art-test__/graphics/mixing-vat-stirrer.png", width = 124, height = 90, scale = 0.5, shift = {0, -0.703125}, frame_count = 12, line_length = 4 },
      { filename = "__entity-art-test__/graphics/mixing-vat-east-shadow.png", width = 238, height = 186, scale = 0.5, shift = {0.359375, 0}, repeat_count = 12, draw_as_shadow = true },
    } },
    south = { layers = {
      { filename = "__entity-art-test__/graphics/mixing-vat-south.png", width = 208, height = 232, scale = 0.5, shift = {0, 0.015625}, repeat_count = 12 },
      { filename = "__entity-art-test__/graphics/mixing-vat-stirrer.png", width = 124, height = 90, scale = 0.5, shift = {0, -0.703125}, frame_count = 12, line_length = 4 },
      { filename = "__entity-art-test__/graphics/mixing-vat-south-shadow.png", width = 226, height = 208, scale = 0.5, shift = {0.328125, 0.1875}, repeat_count = 12, draw_as_shadow = true },
    } },
    west = { layers = {
      { filename = "__entity-art-test__/graphics/mixing-vat-west.png", width = 204, height = 222, scale = 0.5, shift = {0, -0.09375}, repeat_count = 12 },
      { filename = "__entity-art-test__/graphics/mixing-vat-stirrer.png", width = 124, height = 90, scale = 0.5, shift = {0, -0.703125}, frame_count = 12, line_length = 4 },
      { filename = "__entity-art-test__/graphics/mixing-vat-west-shadow.png", width = 238, height = 186, scale = 0.5, shift = {0.359375, 0}, repeat_count = 12, draw_as_shadow = true },
    } },
  },
  -- The connections in the art. Add the rest of the fluid boxes for the real entity.
  pipe_connections = {
    { flow_direction = "input", position = {0, -1}, direction = defines.direction.north },
    { flow_direction = "output", position = {0, 1}, direction = defines.direction.south },
  },
}
