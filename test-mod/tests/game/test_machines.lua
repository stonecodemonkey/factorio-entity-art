-- Do the machines work like real ones? Run in a hidden game, which draws nothing.
local VAT, FURNACE = "entity-art-mixing-vat", "entity-art-hot-furnace"
local D = defines.direction
local FACING = { north = D.north, east = D.east, south = D.south, west = D.west }

local function make(t, name, x, y, direction)
  local e = t.surface.create_entity({ name = name, position = { x, y }, direction = direction, force = t.player.force })
  assert(e, "couldn't place " .. name)
  return e
end

local function power(t)
  make(t, "electric-energy-interface", 14, 0)
  make(t, "substation", 6, 6)
  make(t, "substation", -6, -6)
end

-- Two plain pipes away from a connection, then an endless source or drain.
local function pipe_out(t, machine, index, fluid, amount)
  local c = machine.get_fluid_box_pipe_connections(index)[1]
  local dx, dy = c.target_position.x - c.position.x, c.target_position.y - c.position.y
  local first = make(t, "pipe", c.target_position.x, c.target_position.y)
  make(t, "pipe", c.target_position.x + dx, c.target_position.y + dy)
  local e = make(t, "infinity-pipe", c.target_position.x + dx * 2, c.target_position.y + dy * 2)
  e.set_infinity_pipe_filter({ name = fluid, percentage = amount, mode = "exactly" })
  return first
end

local tests = {}

for name, direction in pairs(FACING) do
  tests["vat facing " .. name .. ": pipes and inserters feed and empty it"] = function(t)
    power(t)
    local vat = make(t, VAT, 0.5, 0.5, direction)
    vat.set_recipe("entity-art-mixing")
    t.equal(vat.direction, direction, "direction")
    pipe_out(t, vat, 1, "water", 1)
    local out = pipe_out(t, vat, 2, "crude-oil", 0.1)
    -- The inserters go on the two sides without pipes. An inserter points at what it takes from.
    local upright = direction == D.north or direction == D.south
    local x, y = upright and 1 or 0, upright and 0 or 1
    local source = make(t, "steel-chest", 0.5 - 3 * x, 0.5 - 3 * y)
    source.insert({ name = "coal", count = 50 })
    local full = make(t, "steel-chest", 0.5 + 3 * x, 0.5 + 3 * y)
    make(t, "inserter", 0.5 - 2 * x, 0.5 - 2 * y, upright and D.west or D.north)
    make(t, "inserter", 0.5 + 2 * x, 0.5 + 2 * y, upright and D.west or D.north)
    t.after(900, function()
      t.ok(vat.products_finished >= 5, "only " .. vat.products_finished .. " crafts")
      t.ok(source.get_item_count("coal") < 50, "the inserter took no coal")
      t.ok(full.get_item_count("stone") >= 3, "the inserter took out only " .. full.get_item_count("stone"))
      t.ok(out.get_fluid_count("crude-oil") > 0, "no crude oil in the pipe outside")
      t.note(vat.products_finished .. " crafts, " .. full.get_item_count("stone") .. " taken out")
    end)
  end
end

tests["a pipe beside the vat, away from its pipe ends, stays dry"] = function(t)
  local vat = make(t, VAT, 0.5, 0.5, D.north)
  vat.set_recipe("entity-art-mixing")
  vat.insert_fluid({ name = "water", amount = 500 })
  local wrong = make(t, "pipe", 1.5, -1.5)
  t.after(60, function() t.equal(wrong.get_fluid_count("water"), 0) end)
end

tests["turning the vat moves its pipe ends"] = function(t)
  local vat = make(t, VAT, 0.5, 0.5, D.north)
  vat.set_recipe("entity-art-mixing")
  local seen = {}
  for i = 1, 4 do
    local p = vat.get_fluid_box_pipe_connections(1)[1].target_position
    seen[i] = (p.x - 0.5) .. "," .. (p.y - 0.5)
    t.ok(vat.rotate({ by_player = t.player }), "it wouldn't turn")
  end
  t.equal(table.concat(seen, " "), "0,-2 2,0 0,2 -2,0")
  t.equal(vat.direction, D.north, "after a full turn")
end

tests["furnace: inserters bring ore from a belt and coal from a chest, and take plates out"] = function(t)
  power(t)
  local furnace = make(t, FURNACE, 0.5, 0.5)
  for y = -3, 3 do make(t, "transport-belt", -2.5, y + 0.5, D.south) end
  local ore = make(t, "steel-chest", -2.5, -4.5)
  ore.insert({ name = "iron-ore", count = 50 })
  make(t, "inserter", -2.5, -3.5, D.north)
  make(t, "inserter", -1.5, 0.5, D.west)
  make(t, "steel-chest", 0.5, -2.5).insert({ name = "coal", count = 10 })
  make(t, "inserter", 0.5, -1.5, D.north)
  make(t, "inserter", 2.5, 0.5, D.west)
  local plates = make(t, "steel-chest", 3.5, 0.5)
  t.after(1500, function()
    t.ok(plates.get_item_count("iron-plate") >= 5, "only " .. plates.get_item_count("iron-plate") .. " plates")
    t.ok(furnace.products_finished >= 5, "crafts")
    t.note(plates.get_item_count("iron-plate") .. " plates")
  end)
end

tests["the furnace has no white light of its own at night"] = function(t)
  local color = prototypes.entity[FURNACE].burner_prototype.light_flicker.color
  t.equal(color.r + color.g + color.b, 0)
end

tests["both can be crafted and placed by hand, block their 3x3 tiles, and be picked up"] = function(t)
  for i, name in ipairs({ VAT, FURNACE }) do
    local y = i * 10 + 0.5
    t.player.teleport({ 0, y + 4 }, t.surface)
    t.player.insert({ name = "iron-plate", count = 10 })
    t.equal(t.player.begin_crafting({ recipe = name, count = 1 }), 1, "crafting " .. name .. " by hand")
    t.player.cancel_crafting({ index = 1, count = 1 })
    t.player.remove_item({ name = "iron-plate", count = 10 })
    t.player.cursor_stack.set_stack({ name = name, count = 1 })
    t.player.build_from_cursor({ position = { 0.5, y } })
    local e = t.surface.find_entity(name, { 0.5, y })
    t.ok(e, name .. " wasn't built")
    t.equal(e.tile_width .. "x" .. e.tile_height, "3x3")
    t.ok(not t.surface.can_place_entity({ name = name, position = { 2.5, y } }), "two of them overlap")
    t.ok(t.surface.can_place_entity({ name = name, position = { 3.5, y } }), "they don't fit side by side")
    t.ok(t.player.mine_entity(e, true), "couldn't pick it up")
    t.equal(t.player.get_item_count(name), 1, "items back")
    t.player.clear_cursor()
    t.player.remove_item({ name = name, count = 1 })
  end
end

return tests
