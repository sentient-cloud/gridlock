include <config.scad>
include <hub.scad>

$fn=64;

x_dirs = [90, 180];
y_dirs = [0, -45];

hub(x_dirs=x_dirs, y_dirs=y_dirs, len=$vert_len, hole_depth=$hole_depth, od=$pipe_od, id=$pipe_id);
