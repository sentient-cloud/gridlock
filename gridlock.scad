include <config.scad>
include <hub.scad>

function get_y_connections(
  ix,
  iy,
  layer_idx,
  grid_size,
  prev_grid_size,
  next_grid_size
) =
  let (max_grid = max($layer_sizes)) let (grid_ofs = max_grid - grid_size)

  let (diff_next = (next_grid_size - grid_size) / 2) let (diff_prev = (prev_grid_size - grid_size) / 2)

  let (diag1_up = ( (ix + grid_ofs / 2 + layer_idx) % 2) == 0)

  let (diag1_down = ( (ix + grid_ofs / 2 + layer_idx - 1) % 2) == 0)

  let (diag2_up = ( (ix + grid_ofs / 2 + layer_idx) % 2) == 1)

  let (diag2_down = ( (ix + grid_ofs / 2 + layer_idx - 1) % 2) == 1)

  concat(
    // up where next layer is larger or equal
    diff_next >= 0 ? [0] : [],

    // up where next layer is smaller
    diff_next < 0 && next_grid_size != -1 && (ix >= -diff_next) && (ix < grid_size + diff_next) && (iy >= -diff_next) && (iy < grid_size + diff_next) ? [0]
    : [],

    // down where prev layer is larger or equal
    diff_prev >= 0 ? [180] : [],

    // down where prev layer is smaller
    diff_prev < 0 && prev_grid_size != -1 && (ix >= -diff_prev) && (ix < grid_size + diff_prev) && (iy >= -diff_prev) && (iy < grid_size + diff_prev) ? [180]
    : [],

    // diag1 DOWN where prev layer is smaller
    diag1_down && diff_prev < 0 && prev_grid_size != -1 && (ix >= -diff_prev) && (ix < grid_size + diff_prev) && (iy >= -diff_prev) && (iy < grid_size + diff_prev - 1) ? [225]
    : [],

    // diag1 DOWN where prev layer is larger or equal
    diag1_down && diff_prev >= 0 && ix < grid_size && iy < grid_size - 1 ? [225] : [],

    // diag1 UP where next layer is smaller
    diag1_up && diff_next < 0 && next_grid_size != -1 && (ix >= -diff_next) && (ix < grid_size + diff_next) && (iy >= -diff_next + 1) && (iy < grid_size + diff_next) ? [45]
    : [],

    // diag1 UP where next layer is larger or equal
    diag1_up && diff_next >= 0 && next_grid_size != -1 && iy > diff_next - 2 && iy > 0 ? [45] : [],

    // diag2 DOWN where prev layer is smaller
    diag2_down && diff_prev < 0 && prev_grid_size != -1 && (ix >= -diff_prev) && (ix < grid_size + diff_prev) && (iy >= -diff_prev + 1) && (iy < grid_size + diff_prev) ? [-225]
    : [],

    // diag2 DOWN where prev layer is larger or equal
    diag2_down && diff_prev >= 0 && ix < grid_size && iy > 0 ? [-225] : [],

    // diag2 UP where next layer is smaller
    diag2_up && diff_next < 0 && next_grid_size != -1 && (ix >= -diff_next) && (ix < grid_size + diff_next) && (iy >= -diff_next) && (iy < grid_size + diff_next - 1) ? [-45]
    : [],

    // diag2 UP where next layer is larger or equal
    diag2_up && diff_next >= 0 && ix < grid_size && iy < grid_size - 1 ? [-45] : [],

    []
  );

function get_x_connections(ix, iy, grid_size) =
  concat(
    ix > 0 ? [180] : [],
    ix < grid_size - 1 ? [0] : [],
    iy > 0 ? [270] : [],
    iy < grid_size - 1 ? [90] : []
  );

module layer(
  layer_idx,
  grid_size,
  prev_grid_size,
  next_grid_size,
  spacing,
  len,
  od,
  id,
  hole_depth
) {
  for (ix = [0:grid_size - 1]) {
    for (iy = [0:grid_size - 1]) {
      ofs = grid_size / 2 - 0.5;

      xpos = (ix - ofs) * spacing;
      ypos = (iy - ofs) * spacing;
      zpos = layer_idx * spacing;

      x_dirs = get_x_connections(ix, iy, grid_size);
      y_dirs = get_y_connections(
        ix, iy, layer_idx, grid_size,
        prev_grid_size, next_grid_size
      );

      echo(x_dirs, y_dirs);

      translate([xpos, ypos, zpos])
        hub(
          x_dirs=x_dirs, y_dirs=y_dirs,
          len=len, hole_depth=hole_depth, od=od, id=id
        );
    }
  }
}

for (layer_idx = [0:len($layer_sizes) - 1]) {
  grid_size = $layer_sizes[layer_idx];
  prev_grid_size = layer_idx > 0 ? $layer_sizes[layer_idx - 1] : -1;
  next_grid_size = layer_idx < len($layer_sizes) - 1 ? $layer_sizes[layer_idx + 1] : -1;

  layer(
    layer_idx=layer_idx, grid_size=grid_size,
    prev_grid_size=prev_grid_size, next_grid_size=next_grid_size,
    spacing=$spacing, len=$vert_len, od=$pipe_od, id=$pipe_id, hole_depth=$hole_depth
  );
}
