-- Our machines at work, and beside the game's own: python tools/modkit.py look factory
-- Type /night and /day in the game to change the light.
local VAT, FURNACE = "entity-art-mixing-vat", "entity-art-hot-furnace"
local D = defines.direction

return function(s)
  local surface, force = s.surface, s.player.force
  local function make(name, x, y, direction)
    local e = surface.create_entity({ name = name, position = { x, y }, direction = direction, force = force })
    assert(e, "couldn't place " .. name .. " at " .. x .. ", " .. y)
    return e
  end
  local function source(item, x, y)          -- a chest that never runs out
    make("infinity-chest", x, y).set_infinity_container_filter(1, { name = item, count = 50, mode = "exactly" })
  end
  local function drain(x, y)                 -- a chest that never fills up
    make("infinity-chest", x, y).remove_unfiltered_items = true
  end
  local function pipe_out(machine, index, fluid, amount)
    local c = machine.get_fluid_box_pipe_connections(index)[1]
    local dx, dy = c.target_position.x - c.position.x, c.target_position.y - c.position.y
    make("pipe", c.target_position.x, c.target_position.y)
    make("pipe", c.target_position.x + dx, c.target_position.y + dy)
    make("infinity-pipe", c.target_position.x + dx * 2, c.target_position.y + dy * 2)
      .set_infinity_pipe_filter({ name = fluid, percentage = amount, mode = "exactly" })
  end

  make("electric-energy-interface", 0, 15)
  for _, x in ipairs({ -11, 0, 11 }) do make("substation", x, -3); make("substation", x, 11) end

  -- Top row: the vat facing all four ways, fed by pipes and inserters.
  for i, direction in ipairs({ D.north, D.east, D.south, D.west }) do
    local x, y = -27.5 + 11 * i, -9.5
    local vat = make(VAT, x, y, direction)
    vat.set_recipe("entity-art-mixing")
    pipe_out(vat, 1, "water", 1)
    pipe_out(vat, 2, "crude-oil", 0.1)
    local upright = i % 2 == 1
    local a, b = upright and 1 or 0, upright and 0 or 1
    source("coal", x - 3 * a, y - 3 * b)
    make("inserter", x - 2 * a, y - 2 * b, upright and D.west or D.north)
    make("inserter", x + 2 * a, y + 2 * b, upright and D.west or D.north)
    drain(x + 3 * a, y + 3 * b)
  end

  -- Bottom left: the furnace, with ore on a belt and coal from a chest.
  local x, y = -12.5, 6.5
  make(FURNACE, x, y)
  source("iron-ore", x - 3, y - 6)
  make("inserter", x - 3, y - 5, D.north)
  for i = -4, 3 do make("transport-belt", x - 3, y + i, D.south) end
  make("inserter", x - 2, y, D.west)
  source("coal", x, y - 3)
  make("inserter", x, y - 2, D.north)
  make("inserter", x + 2, y, D.west)
  for i = 0, 3 do make("transport-belt", x + 3, y + i, D.south) end
  make("inserter", x + 3, y + 4, D.north)
  drain(x + 3, y + 5)

  -- Bottom right: ours between the game's own machines, all working.
  local row = {
    { "assembling-machine-2", -4.5, "iron-gear-wheel" }, { VAT, -0.5, "entity-art-mixing" },
    { "chemical-plant", 3.5, "plastic-bar" }, { FURNACE, 7.5 }, { "electric-furnace", 11.5 }, { "steel-furnace", 15 },
  }
  local machines = {}
  for _, r in ipairs(row) do
    local e = make(r[1], r[2], r[1] == "steel-furnace" and 7 or 6.5, D.north)
    if r[3] then e.set_recipe(r[3]) end
    machines[#machines + 1] = e
  end
  local function top_up()
    for _, e in ipairs(machines) do
      if e.valid then
        for _, item in ipairs({ "iron-plate", "coal" }) do e.insert({ name = item, count = 20 }) end
        if e.type == "furnace" then e.insert({ name = "iron-ore", count = 20 }) end
        for _, fluid in ipairs({ "water", "petroleum-gas" }) do
          if e.name == VAT and fluid == "water" or e.name == "chemical-plant" and fluid == "petroleum-gas" then
            e.insert_fluid({ name = fluid, amount = 200 })
          end
        end
        local out = e.get_output_inventory()
        if out then out.clear() end
      end
    end
  end

  for item, count in pairs({ [VAT] = 10, [FURNACE] = 10, pipe = 100, inserter = 50, ["iron-chest"] = 20, coal = 200, ["transport-belt"] = 100 }) do
    s.player.insert({ name = item, count = count })
  end
  local function light(dark)
    surface.always_day = not dark
    surface.freeze_daytime = true
    surface.daytime = dark and 0.5 or 0
  end
  commands.add_command("night", "Make it night", function() light(true) end)
  commands.add_command("day", "Make it day", function() light(false) end)

  -- The game's own pictures, in script-output/entity-art-test. The hidden game skips them.
  local function shoot(name, px, py, w, h, zoom)
    game.take_screenshot({ surface = surface, position = { px, py }, resolution = { w * 32 * zoom, h * 32 * zoom }, zoom = zoom,
      path = "entity-art-test/" .. name .. ".png", show_entity_info = false, show_gui = false, force_render = true })
  end
  local function shoot_all(when)
    shoot(when .. "-all", 0, 0.5, 46, 32, 1)
    shoot(when .. "-vats-1", -11, -9.5, 21, 12, 2)
    shoot(when .. "-vats-2", 11, -9.5, 21, 12, 2)
    shoot(when .. "-row", 5.25, 6.5, 24, 7, 2)
    shoot(when .. "-furnace", -12.5, 5.5, 12, 14, 3)
  end
  local n = 0
  top_up()
  script.on_nth_tick(60, function()
    n = n + 1
    top_up()
    -- A picture is taken at the end of the tick, so change the light a second later.
    if n == 10 then shoot_all("day")
    elseif n == 11 then light(true)
    elseif n == 12 then shoot_all("night")
    elseif n == 13 then light(false)
    elseif n == 14 then s.player.print("Everything here is running. Type /night or /day to change the light. Close the game when you've seen enough.") end
  end)
end
