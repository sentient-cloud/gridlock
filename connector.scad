module connector(len = 20, outer_d = 10, pin_d = 6, pin_len = 3) {
  union() {
    translate([0, 0, pin_len])
      cylinder(h=len, d=outer_d, center=false);

    cylinder(h=pin_len*2 + len, d=pin_d, center=false);
  }
}
