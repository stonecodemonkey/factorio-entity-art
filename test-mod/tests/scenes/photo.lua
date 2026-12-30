-- Pictures of our machines in the game, with none of the game's own art in view:
--   python tools/modkit.py look photo
-- They land in %APPDATA%\Factorio\script-output\entity-art-photo.
local X, Y = 80, 60   -- far from the player, who would be in the picture
local D = defines.direction

return function(s)
  local surface, force = s.surface, s.player.force
  rendering.draw_sprite({ sprite = "entity-art-soil", target = { X, Y }, surface = surface, render_layer = "ground-patch" })
  local vats = {}
  local function make(name, x, y, direction)
    local e = surface.create_entity({ name = name, position = { X + x, Y + y }, direction = direction, force = force })
    assert(e, "couldn't place " .. name)
    return e
  end
  for _, v in ipairs({ { -5, -2.5, D.north }, { 0, -2.5, D.east }, { -5, 2.5, D.south }, { 0, 2.5, D.west } }) do
    local vat = make("entity-art-mixing-vat-photo", v[1], v[2], v[3])
    vat.set_recipe("entity-art-mixing")
    vats[#vats + 1] = vat
  end
  make("entity-art-hot-furnace", 5, -2.5)                 -- stays cold
  local hot = make("entity-art-hot-furnace", 5, 2.5)
  local function top_up()
    for _, vat in ipairs(vats) do
      if vat.valid then
        vat.insert({ name = "coal", count = 5 })
        vat.insert_fluid({ name = "water", amount = 200 })
        vat.get_output_inventory().clear()
        vat.extract_fluid({ name = "crude-oil", amount = 1000 })
      end
    end
    if hot.valid then
      hot.insert({ name = "coal", count = 5 })
      hot.insert({ name = "iron-ore", count = 10 })
      hot.get_output_inventory().clear()
    end
  end
  top_up()

  -- Nothing but our six machines may be in the picture.
  local seen = surface.find_entities_filtered({ area = { { X - 12, Y - 10 }, { X + 12, Y + 10 } } })
  for _, e in ipairs(seen) do assert(e.name:find("^entity%-art%-"), e.name .. " is in the picture") end
  assert(#seen == 6, #seen .. " things in the picture")

  local function shoot(name)
    game.take_screenshot({ surface = surface, position = { X, Y }, resolution = { 960, 640 }, zoom = 2, path = "entity-art-photo/" .. name .. ".png",
      show_entity_info = false, show_gui = false, hide_clouds = true, hide_fog = true, force_render = true })
  end
  local n = 0
  script.on_nth_tick(60, function()
    n = n + 1
    top_up()
    if n == 5 then shoot("day")
    elseif n == 6 then surface.always_day = false; surface.freeze_daytime = true; surface.daytime = 0.5
    elseif n == 7 then shoot("night")
    elseif n == 8 then s.player.print("The pictures are taken. You can close the game.") end
  end)
end
