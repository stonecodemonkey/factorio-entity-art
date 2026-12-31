-- For the tests and the train scene: lays a closed loop of track that passes through every heading,
-- and puts a train on it.
local loop = {}

-- Straight pieces (S), and turns of a sixteenth to the right (R) or left (L). Laid twice, it closes.
local HALF = "SSSSSSSSSSSSSSSSSSSS RR S RR S RR S RR"

-- The same with an S-bend, and long straights in all eight main directions.
loop.LONG = "SSSSSSSSSSSSSSSSSSSS LL RR S RR SSSSSSSS RR SSSSSSSS RR SSSSSSSS RR"

function loop.lay(surface, force, x, y, half)
  half = half or HALF
  local first = surface.create_entity({ name = "straight-rail", position = { x, y }, direction = defines.direction.east, force = force })
  assert(first, "couldn't place the first rail")
  local rails = {}
  local tip = first.get_rail_end(defines.rail_direction.front)
  if tip.location.position.x < x then tip = first.get_rail_end(defines.rail_direction.back) end
  for step in (half .. half):gmatch("%a") do
    local want = (tip.location.direction + (step == "R" and 1 or step == "L" and -1 or 0)) % 16
    local found
    for _, e in ipairs(tip.get_rail_extensions("rail")) do
      if e.goal.direction == want and not e.name:find("elevated") and not e.name:find("ramp") then found = e end
    end
    assert(found, "no rail fits after " .. #rails)
    local rail = surface.find_entity(found.name, found.position)
    if not (rail and rail.direction == found.direction) then
      rail = surface.create_entity({ name = found.name, position = found.position, direction = found.direction, force = force })
      assert(rail, "couldn't place rail " .. #rails + 1)
      rails[#rails + 1] = rail
    end
    local turn = step == "R" and "right" or step == "L" and "left" or "straight"
    assert(tip.move_forward(defines.rail_connection_direction[turn]), "the rails don't join at " .. #rails)
  end
  -- The last bend ends where the first rail does, so the loop is whole without it.
  first.destroy()
  return rails, tip.move_forward(defines.rail_connection_direction.straight) and tip.rail == rails[1]
end

-- The first name is at the front, at x, y. The train points east, unless told to point west.
function loop.train(surface, force, x, y, names, direction)
  direction = direction or defines.direction.east
  local back = direction == defines.direction.west and 7 or -7
  local cars = {}
  for i, name in ipairs(names) do
    cars[i] = surface.create_entity({ name = name, position = { x + (i - 1) * back, y }, direction = direction, force = force })
    assert(cars[i], "couldn't place " .. name)
  end
  return cars
end

-- Puts a car behind another on a straight that runs east, trying distances until the game couples them.
-- side -1 is a train heading east, 1 is one heading west.
function loop.couple(surface, force, name, ahead, want, side)
  side = side or -1
  local count, tried = #ahead.train.carriages, {}
  for _, d in ipairs({ 0, -0.1, -0.2, -0.25, -0.3, -0.4, -0.5, -0.6, -0.75, -0.9, -1, -1.1, -1.2, -1.3, -1.4, -1.5, -2, 0.25, 0.5, 1 }) do
    local car = surface.create_entity({ name = name, position = { ahead.position.x + side * (want + d), ahead.position.y }, direction = side < 0 and defines.direction.east or defines.direction.west, force = force })
    if car and car.valid then
      if #car.train.carriages > count then return car, d end
      for _, way in pairs(defines.rail_direction) do car.connect_rolling_stock(way) end
      if #car.train.carriages > count then return car, d end
      tried[#tried + 1] = ("%.2f alone"):format(d); car.destroy()
    else tried[#tried + 1] = ("%.2f refused"):format(d) end
  end
  error(name .. " doesn't couple: " .. table.concat(tried, ", "))
end

return loop
