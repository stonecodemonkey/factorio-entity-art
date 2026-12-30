-- Two working machines that wear our art. The files in art/ are written by scripts/make_sheets.py and used unchanged.
local vat = require("art.mixing-vat")
local furnace = require("art.hot-furnace")
local graphics = "__entity-art-test__/graphics/"

-- One fluid box for each pipe in the art. The caps on open ends are the game's own.
local fluid_boxes = {}
for _, connection in ipairs(vat.pipe_connections) do
  fluid_boxes[#fluid_boxes + 1] = {
    production_type = connection.flow_direction,
    volume = 1000,
    pipe_covers = pipecoverspictures(),
    pipe_connections = { connection },
  }
end

data:extend({
  {
    type = "assembling-machine",
    name = "entity-art-mixing-vat",
    icon = graphics .. "mixing-vat-icon.png",
    flags = { "placeable-neutral", "placeable-player", "player-creation" },
    minable = { mining_time = 0.2, result = "entity-art-mixing-vat" },
    max_health = 300,
    collision_box = { { -1.2, -1.2 }, { 1.2, 1.2 } },
    selection_box = { { -1.5, -1.5 }, { 1.5, 1.5 } },
    drawing_box_vertical_extension = 0.5,
    crafting_categories = { "entity-art-mixing" },
    crafting_speed = 1,
    energy_source = { type = "electric", usage_priority = "secondary-input" },
    energy_usage = "200kW",
    fluid_boxes = fluid_boxes,
    graphics_set = { animation = vat.animation },
  },
  {
    type = "furnace",
    name = "entity-art-hot-furnace",
    icon = graphics .. "hot-furnace-icon.png",
    flags = { "placeable-neutral", "placeable-player", "player-creation" },
    minable = { mining_time = 0.2, result = "entity-art-hot-furnace" },
    max_health = 300,
    collision_box = { { -1.2, -1.2 }, { 1.2, 1.2 } },
    selection_box = { { -1.5, -1.5 }, { 1.5, 1.5 } },
    drawing_box_vertical_extension = 0.5,
    crafting_categories = { "smelting" },
    crafting_speed = 2,
    source_inventory_size = 1,
    result_inventory_size = 1,
    -- Without light_flicker, a burning machine gets a white light that shows its whole body at night.
    energy_source = { type = "burner", fuel_inventory_size = 1, light_flicker = { color = { 0, 0, 0 } } },
    energy_usage = "180kW",
    graphics_set = { animation = furnace.animation, working_visualisations = furnace.working_visualisations },
  },
  { type = "recipe-category", name = "entity-art-mixing" },
  {
    -- Something that needs an item and a fluid, and makes both.
    type = "recipe",
    name = "entity-art-mixing",
    icon = "__base__/graphics/icons/fluid/crude-oil.png",
    subgroup = "production-machine",
    categories = { "entity-art-mixing" },
    enabled = true,
    energy_required = 1,
    ingredients = { { type = "item", name = "coal", amount = 1 }, { type = "fluid", name = "water", amount = 20 } },
    results = { { type = "item", name = "stone", amount = 1 }, { type = "fluid", name = "crude-oil", amount = 20 } },
  },
})

for _, name in ipairs({ "mixing-vat", "hot-furnace" }) do
  data:extend({
    {
      type = "item",
      name = "entity-art-" .. name,
      icon = graphics .. name .. "-icon.png",
      subgroup = "production-machine",
      stack_size = 50,
      place_result = "entity-art-" .. name,
    },
    {
      type = "recipe",
      name = "entity-art-" .. name,
      enabled = true,
      energy_required = 1,
      ingredients = { { type = "item", name = "iron-plate", amount = 10 } },
      results = { { type = "item", name = "entity-art-" .. name, amount = 1 } },
    },
  })
end

-- For tests/scenes/photo.lua only: a vat without the game's pipe caps, and our own soil, so that
-- pictures taken in the game hold none of its art.
local photo = table.deepcopy(data.raw["assembling-machine"]["entity-art-mixing-vat"])
photo.name = "entity-art-mixing-vat-photo"
photo.localised_name = { "entity-name.entity-art-mixing-vat" }
photo.hidden = true
photo.minable = nil
photo.energy_source = { type = "void" }
for _, box in ipairs(photo.fluid_boxes) do box.pipe_covers = nil end
data:extend({
  photo,
  { type = "sprite", name = "entity-art-soil", filename = graphics .. "photo-soil.png", width = 1024, height = 704, scale = 0.5 },
})
