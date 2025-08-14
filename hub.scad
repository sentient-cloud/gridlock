module pipe(len = 20, od = 10, id = 6) {
  difference() {
    cylinder(h=len, d=od, center=false);
    cylinder(h=len + 0.1, d=id, center=false);
  }
}

module hub(
  x_dirs = [],
  y_dirs = [],
  len = 10,
  hole_depth = 5,
  od = 6,
  id = 3
) {
  sphere(d=od);

  for (a = x_dirs) {
    // extend the diagonal so that the od edge aligns
    len2 = (a % 90 == 0) ? len : len + (sqrt(2) * len - len - od / 2);

    rotate([0, 0, a])
      rotate([0, 90, 0])
        pipe(len2, od, id);

    rotate([0, 0, a])
      rotate([0, 90, 0])
        pipe(len2 - hole_depth, od, 0);
  }

  for (a = y_dirs) {
    len2 = (a % 90 == 0) ? len : len + (sqrt(2) * len - len - od / 2);

    rotate([a, 0, 0])
      pipe(len2, od, id);

    rotate([a, 0, 0])
      pipe(len2 - hole_depth, od, 0);
  }
}