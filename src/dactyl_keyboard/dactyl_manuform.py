import getopt
import os
import os.path as path
import sys
from pathlib import Path

import numpy as np
from numpy import pi

from dactyl_keyboard.clusters.carbonfet import CarbonfetCluster
from dactyl_keyboard.clusters.custom_cluster import CustomCluster
from dactyl_keyboard.clusters.default_cluster import DefaultCluster
from dactyl_keyboard.clusters.mini import MiniCluster
from dactyl_keyboard.clusters.minidox import MinidoxCluster
from dactyl_keyboard.clusters.trackball_btu import TrackballBTU
from dactyl_keyboard.clusters.trackball_cj import TrackballCJ
from dactyl_keyboard.clusters.trackball_orbyl import TrackballOrbyl
from dactyl_keyboard.clusters.trackball_wilder import TrackballWild
from dactyl_keyboard.config import DactylConfig, load_config

CURRENT_DIR = Path(__file__).parent  # dactyl_keyboard directory
PROJECT_ROOT = CURRENT_DIR.parent.parent


def deg2rad(degrees: float) -> float:
    return degrees * pi / 180


def rad2deg(rad: float) -> float:
    return rad * 180 / pi


debug_exports = False
debug_trace = False


def debugprint(info):
    if debug_trace:
        print(info)


###############################################
# BOOTSTRAP
###############################################

## IMPORT DEFAULT CONFIG IN CASE NEW PARAMETERS EXIST


def make_dactyl():
    right_cluster = None
    left_cluster = None

    left_wall_x_offset = 8
    left_wall_x_row_offsets = [8, 8, 8, 8, 8, 8]
    left_wall_z_offset = 3
    left_wall_lower_y_offset = 0
    left_wall_lower_z_offset = 0

    symmetry = None
    column_style = None
    save_path = PROJECT_ROOT / "things"

    def cluster(side="right"):
        return right_cluster if side == "right" else left_cluster

    # Load configuration from file
    config_path = CURRENT_DIR / "run_config.json"

    ## CHECK FOR CONFIG FILE AND WRITE TO ANY VARIABLES IN FILE.
    opts, args = getopt.getopt(sys.argv[1:], "", ["config=", "save_path="])
    for opt, arg in opts:
        if opt == "--config":
            config_path = PROJECT_ROOT / "configs" / (arg + ".json")
        elif opt == "--save_path":
            print("save_path set to argument: ", arg)
            save_path = arg

    # Load the configuration
    print(f"Loading configuration from: {config_path}")
    config = load_config(config_path)

    # Apply OLED configuration if specified
    if config.oled_mount_type is not None and config.oled_mount_type != "NONE":
        config.apply_oled_configuration(config.oled_mount_type)

    # Handle config name and save path
    if config.save_name not in ["", None]:
        config_name = config.save_name
    else:
        config_name = config.config_name

    # Set up save path
    if config.save_dir not in ["", None, "."]:
        save_path = Path(config.save_dir)
        print("save_path set to config.save_dir json setting: ", save_path)

    # Handle ENGINE
    if config.ENGINE not in ["solid", "cadquery"]:
        print("Engine Not Found in Config or invalid, defaulting to solid")
        config.ENGINE = "solid"
    else:
        print("Found Current Engine in Config = {}".format(config.ENGINE))

    parts_path = CURRENT_DIR / "parts"

    dir_exists = save_path.is_dir()
    if not dir_exists:
        os.makedirs(save_path, exist_ok=True)

    ###############################################
    # END BOOTSTRAP
    ###############################################

    ####################################################
    # HELPER FUNCTIONS TO MERGE CADQUERY AND OPENSCAD
    ####################################################

    if config.ENGINE == "cadquery":
        import dactyl_keyboard.helpers_cadquery as engine
    else:
        import dactyl_keyboard.helpers_solid as engine

    ####################################################
    # END HELPER FUNCTIONS
    ####################################################

    if config.nrows > 5:
        column_style = config.column_style_gt5
    else:
        column_style = config.column_style

    centerrow = config.nrows - config.centerrow_offset

    lastrow = config.nrows - 1
    cornerrow = lastrow - 1
    lastcol = config.ncols - 1

    oled_row = config.nrows - 1
    plate_file = None

    # Derived values
    if config.plate_style in ["NUB", "HS_NUB"]:
        keyswitch_height = config.nub_keyswitch_height
        keyswitch_width = config.nub_keyswitch_width
    elif config.plate_style in ["UNDERCUT", "HS_UNDERCUT", "NOTCH", "HS_NOTCH"]:
        keyswitch_height = config.undercut_keyswitch_height
        keyswitch_width = config.undercut_keyswitch_width
    else:
        keyswitch_height = config.hole_keyswitch_height
        keyswitch_width = config.hole_keyswitch_width

    if "HS_" in config.plate_style:
        symmetry = "asymmetric"
        pname = r"hot_swap_plate"
        if config.plate_file_name is not None:
            pname = config.plate_file_name
        plate_file = parts_path / pname
        # plate_offset = 0.0 # this overwrote the config variable

    if (
        config.trackball_in_wall or ("TRACKBALL" in config.thumb_style)
    ) and not config.ball_side == "both":
        symmetry = "asymmetric"
    else:
        symmetry = config.symmetry

    mount_width = keyswitch_width + 2 * config.plate_rim
    mount_height = keyswitch_height + 2 * config.plate_rim
    mount_thickness = config.plate_thickness

    if config.default_1U_cluster and config.thumb_style == "DEFAULT":
        double_plate_height = (0.7 * config.sa_double_length - mount_height) / 3
    elif config.thumb_style == "DEFAULT":
        double_plate_height = (0.95 * config.sa_double_length - mount_height) / 3
    else:
        double_plate_height = (config.sa_double_length - mount_height) / 3

    if config.oled_mount_type is not None and config.oled_mount_type != "NONE":
        oled_left_wall_x_offset_override = getattr(
            config,
            "config.oled_left_wall_x_offset_override",
            config.tbiw_left_wall_x_offset_override,
        )
        oled_left_wall_z_offset_override = getattr(
            config, "config.oled_left_wall_z_offset_override", 0.0
        )
        oled_left_wall_lower_y_offset = getattr(
            config, "config.oled_left_wall_lower_y_offset", 0.0
        )
        oled_left_wall_lower_z_offset = getattr(
            config, "config.oled_left_wall_lower_z_offset", 0.0
        )
        left_wall_x_offset = config.oled_left_wall_x_offset_override
        if config.nrows == 4:
            left_wall_x_row_offsets = [22, 22, 22, 22]
        elif config.nrows == 5:
            left_wall_x_row_offsets = [22, 22, 22, 8, 8]
        elif config.nrows == 6:
            left_wall_x_row_offsets = [22, 22, 22, 8, 8, 8]
        # left_wall_x_row_offsets = [22 if row > oled_row else 8 for row in range(lastrow)]
        left_wall_z_offset = config.oled_left_wall_z_offset_override
        left_wall_lower_y_offset = config.oled_left_wall_lower_y_offset
        left_wall_lower_z_offset = config.oled_left_wall_lower_z_offset
    else:
        left_wall_x_offset = config.left_wall_x_offset
        left_wall_z_offset = config.left_wall_z_offset
        left_wall_lower_y_offset = config.left_wall_lower_y_offset
        left_wall_lower_z_offset = config.left_wall_lower_z_offset

    cap_top_height = config.plate_thickness + config.sa_profile_key_height
    row_radius = ((mount_height + config.extra_height) / 2) / (
        np.sin(config.alpha / 2)
    ) + cap_top_height
    column_radius = (
        ((mount_width + config.extra_width) / 2) / (np.sin(config.beta / 2))
    ) + cap_top_height
    wide_column_radius = (
        ((mount_width + config.extra_width_15u) / 2) / (np.sin(config.beta / 2))
    ) + cap_top_height
    column_x_delta = -1 - column_radius * np.sin(config.beta)
    column_base_angle = config.beta * (config.centercol - 2)

    teensy_width = 20
    teensy_height = 12
    teensy_length = 33
    teensy2_length = 53
    teensy_pcb_thickness = 2
    teensy_offset_height = 5
    teensy_holder_top_length = 18
    teensy_holder_width = 7 + teensy_pcb_thickness
    teensy_holder_height = 6 + teensy_width

    if not path.isdir(save_path):
        os.mkdir(save_path)

    def column_offset(column: int) -> list:
        result = config.column_offsets[column]
        # if (config.pinky_1_5U and column == lastcol):
        #     result[0] = result[0] + 1
        return result

    # column_style='fixed'

    def single_plate(cylinder_segments=100, side="right"):
        if config.plate_style in ["NUB", "HS_NUB"]:
            tb_border = (mount_height - keyswitch_height) / 2
            top_wall = engine.box(mount_width, tb_border, config.plate_thickness)
            top_wall = engine.translate(
                top_wall,
                (
                    0,
                    (tb_border / 2) + (keyswitch_height / 2),
                    config.plate_thickness / 2,
                ),
            )

            lr_border = (mount_width - keyswitch_width) / 2
            left_wall = engine.box(lr_border, mount_height, config.plate_thickness)
            left_wall = engine.translate(
                left_wall,
                (
                    (lr_border / 2) + (keyswitch_width / 2),
                    0,
                    config.plate_thickness / 2,
                ),
            )

            side_nub = engine.cylinder(radius=1, height=2.75)
            side_nub = engine.rotate(side_nub, (90, 0, 0))
            side_nub = engine.translate(side_nub, (keyswitch_width / 2, 0, 1))

            nub_cube = engine.box(1.5, 2.75, config.plate_thickness)
            nub_cube = engine.translate(
                nub_cube,
                ((1.5 / 2) + (keyswitch_width / 2), 0, config.plate_thickness / 2),
            )

            side_nub2 = engine.tess_hull(shapes=(side_nub, nub_cube))
            side_nub2 = engine.union([side_nub2, side_nub, nub_cube])

            plate_half1 = engine.union([top_wall, left_wall, side_nub2])
            plate_half2 = plate_half1
            plate_half2 = engine.mirror(plate_half2, "XZ")
            plate_half2 = engine.mirror(plate_half2, "YZ")

            plate = engine.union([plate_half1, plate_half2])

        else:  # 'HOLE' or default, square cutout for non-nub designs.
            plate = engine.box(mount_width, mount_height, mount_thickness)
            plate = engine.translate(plate, (0.0, 0.0, mount_thickness / 2.0))

            shape_cut = engine.box(
                keyswitch_width, keyswitch_height, mount_thickness * 2 + 0.02
            )
            shape_cut = engine.translate(shape_cut, (0.0, 0.0, mount_thickness - 0.01))

            plate = engine.difference(plate, [shape_cut])

        if plate_file is not None:
            socket = engine.import_file(plate_file)
            socket = engine.translate(
                socket, [0, 0, config.plate_thickness + config.plate_offset]
            )
            plate = engine.union([plate, socket])

        if config.plate_style in ["UNDERCUT", "HS_UNDERCUT", "NOTCH", "HS_NOTCH"]:
            if config.plate_style in ["UNDERCUT", "HS_UNDERCUT"]:
                undercut = engine.box(
                    keyswitch_width + 2 * config.clip_undercut,
                    keyswitch_height + 2 * config.clip_undercut,
                    mount_thickness,
                )

            if config.plate_style in ["NOTCH", "HS_NOTCH"]:
                undercut = engine.box(
                    config.notch_width,
                    keyswitch_height + 2 * config.clip_undercut,
                    mount_thickness,
                )
                undercut = engine.union(
                    [
                        undercut,
                        engine.box(
                            keyswitch_width + 2 * config.clip_undercut,
                            config.notch_width,
                            mount_thickness,
                        ),
                    ]
                )

            undercut = engine.translate(
                undercut, (0.0, 0.0, -config.clip_thickness + mount_thickness / 2.0)
            )

            if config.ENGINE == "cadquery" and config.undercut_transition > 0:
                undercut = undercut.faces("+Z").chamfer(
                    config.undercut_transition, config.clip_undercut
                )

            plate = engine.difference(plate, [undercut])

        # if plate_file is not None:
        #     socket = engine.import_file(plate_file)
        #     socket = engine.translate(socket, [0, 0, config.plate_thickness + config.plate_offset])
        #     plate = engine.union([plate, socket])

        if config.plate_holes:
            half_width = config.plate_holes_width / 2.0
            half_height = config.plate_holes_height / 2.0
            x_off = config.plate_holes_xy_offset[0]
            y_off = config.plate_holes_xy_offset[1]
            holes = [
                engine.translate(
                    engine.cylinder(
                        radius=config.plate_holes_diameter / 2,
                        height=config.plate_holes_depth + 0.01,
                    ),
                    (
                        x_off + half_width,
                        y_off + half_height,
                        config.plate_holes_depth / 2 - 0.01,
                    ),
                ),
                engine.translate(
                    engine.cylinder(
                        radius=config.plate_holes_diameter / 2,
                        height=config.plate_holes_depth + 0.01,
                    ),
                    (
                        x_off - half_width,
                        y_off + half_height,
                        config.plate_holes_depth / 2 - 0.01,
                    ),
                ),
                engine.translate(
                    engine.cylinder(
                        radius=config.plate_holes_diameter / 2,
                        height=config.plate_holes_depth + 0.01,
                    ),
                    (
                        x_off - half_width,
                        y_off - half_height,
                        config.plate_holes_depth / 2 - 0.01,
                    ),
                ),
                engine.translate(
                    engine.cylinder(
                        radius=config.plate_holes_diameter / 2,
                        height=config.plate_holes_depth + 0.01,
                    ),
                    (
                        x_off + half_width,
                        y_off - half_height,
                        config.plate_holes_depth / 2 - 0.01,
                    ),
                ),
            ]
            plate = engine.difference(plate, holes)

        if side == "left":
            plate = engine.mirror(plate, "YZ")

        return plate

    # def larger_plate_horizontal()

    def trackball_cutout(segments=100, side="right"):
        shape = engine.cylinder(
            config.trackball_hole_diameter / 2, config.trackball_hole_height
        )
        return shape

    def trackball_socket(btus=False, segments=100, side="right"):
        # shape = engine.sphere(config.ball_diameter / 2)
        # cyl = engine.cylinder(config.ball_diameter / 2 + 4, 20)
        # cyl = engine.translate(cyl, (0, 0, -8))
        # shape = engine.union([shape, cyl])

        tb_file = path.join(parts_path, r"trackball_socket_body_34mm")
        tbcut_file = path.join(parts_path, r"trackball_socket_cutter_34mm")

        if btus:
            tb_file = path.join(parts_path, r"btu_trackball_socket_square")
            tbcut_file = path.join(parts_path, r"trackball_socket_w_btus_cutter")

        sens_file = path.join(parts_path, r"trackball_sensor_mount")
        senscut_file = path.join(parts_path, r"trackball_sensor_cutter")

        # shape = engine.import_file(tb_file)
        # # shape = engine.difference(shape, [engine.import_file(senscut_file)])
        # # shape = engine.union([shape, engine.import_file(sens_file)])
        # cutter = engine.import_file(tbcut_file)

        shape = engine.import_file(tb_file)
        sensor = engine.import_file(sens_file)
        cutter = engine.import_file(tbcut_file)
        cutter = engine.union([cutter, engine.import_file(senscut_file)])

        # return shape, cutter
        return shape, cutter, sensor

    def trackball_ball(segments=100, side="right"):
        shape = engine.sphere(config.ball_diameter / 2)
        return shape

    ################
    ## SA Keycaps ##
    ################

    def sa_cap(Usize=1):
        # MODIFIED TO NOT HAVE THE ROTATION.  NEEDS ROTATION DURING ASSEMBLY
        # sa_length = 18.25

        if Usize == 1:
            bl2 = 18.5 / 2
            bw2 = 18.5 / 2
            m = 17 / 2
            pl2 = 6
            pw2 = 6

        elif Usize == 2:
            bl2 = config.sa_length
            bw2 = config.sa_length / 2
            m = 0
            pl2 = 16
            pw2 = 6

        elif Usize == 1.5:
            bl2 = config.sa_length / 2
            bw2 = 27.94 / 2
            m = 0
            pl2 = 6
            pw2 = 11

        elif Usize == 1.25:  # todo
            bl2 = config.sa_length / 2
            bw2 = 22.64 / 2
            m = 0
            pl2 = 16
            pw2 = 11

        k1 = engine.polyline(
            [(bw2, bl2), (bw2, -bl2), (-bw2, -bl2), (-bw2, bl2), (bw2, bl2)]
        )
        k1 = engine.extrude_poly(outer_poly=k1, height=0.1)
        k1 = engine.translate(k1, (0, 0, 0.05))
        k2 = engine.polyline(
            [(pw2, pl2), (pw2, -pl2), (-pw2, -pl2), (-pw2, pl2), (pw2, pl2)]
        )
        k2 = engine.extrude_poly(outer_poly=k2, height=0.1)
        k2 = engine.translate(k2, (0, 0, 12.0))
        if m > 0:
            m1 = engine.polyline([(m, m), (m, -m), (-m, -m), (-m, m), (m, m)])
            m1 = engine.extrude_poly(outer_poly=m1, height=0.1)
            m1 = engine.translate(m1, (0, 0, 6.0))
            key_cap = engine.hull_from_shapes((k1, k2, m1))
        else:
            key_cap = engine.hull_from_shapes((k1, k2))

        key_cap = engine.translate(key_cap, (0, 0, 5 + config.plate_thickness))

        if config.show_pcbs:
            key_cap = engine.add([key_cap, key_pcb()])

        return key_cap

    def key_pcb():
        shape = engine.box(config.pcb_width, config.pcb_height, config.pcb_thickness)
        shape = engine.translate(shape, (0, 0, -config.pcb_thickness / 2))
        hole = engine.cylinder(config.pcb_hole_diameter / 2, config.pcb_thickness + 0.2)
        hole = engine.translate(hole, (0, 0, -(config.pcb_thickness + 0.1) / 2))
        holes = [
            engine.translate(
                hole,
                (
                    config.pcb_hole_pattern_width / 2,
                    config.pcb_hole_pattern_height / 2,
                    0,
                ),
            ),
            engine.translate(
                hole,
                (
                    -config.pcb_hole_pattern_width / 2,
                    config.pcb_hole_pattern_height / 2,
                    0,
                ),
            ),
            engine.translate(
                hole,
                (
                    -config.pcb_hole_pattern_width / 2,
                    -config.pcb_hole_pattern_height / 2,
                    0,
                ),
            ),
            engine.translate(
                hole,
                (
                    config.pcb_hole_pattern_width / 2,
                    -config.pcb_hole_pattern_height / 2,
                    0,
                ),
            ),
        ]
        shape = engine.difference(shape, holes)

        return shape

    #########################
    ## Placement Functions ##
    #########################

    def rotate_around_x(position, angle):
        # debugprint('rotate_around_x()')
        t_matrix = np.array(
            [
                [1, 0, 0],
                [0, np.cos(angle), -np.sin(angle)],
                [0, np.sin(angle), np.cos(angle)],
            ]
        )
        return np.matmul(t_matrix, position)

    def rotate_around_y(position, angle):
        # debugprint('rotate_around_y()')
        t_matrix = np.array(
            [
                [np.cos(angle), 0, np.sin(angle)],
                [0, 1, 0],
                [-np.sin(angle), 0, np.cos(angle)],
            ]
        )
        return np.matmul(t_matrix, position)

    def apply_key_geometry(
        shape,
        translate_fn,
        rotate_x_fn,
        rotate_y_fn,
        column,
        row,
        column_style=config.column_style,
    ):
        debugprint("apply_key_geometry()")

        column_angle = config.beta * (config.centercol - column)

        column_x_delta_actual = column_x_delta
        # if (config.pinky_1_5U and column == lastcol):
        #     if row >= config.first_1_5U_row and row <= config.last_1_5U_row:
        #         column_x_delta_actual = column_x_delta - 1.5
        #         column_angle = config.beta * (config.centercol - column - 0.27)
        offset_for_column = 0
        if config.pinky_1_5U and column == lastcol:
            if row >= config.first_1_5U_row and row <= config.last_1_5U_row:
                offset_for_column = 4.7625

        if column_style == "orthographic":
            column_z_delta = column_radius * (1 - np.cos(column_angle))
            shape = translate_fn(shape, [0, 0, -row_radius])
            shape = rotate_x_fn(shape, config.alpha * (centerrow - row))
            shape = translate_fn(shape, [0, 0, row_radius])
            shape = rotate_y_fn(shape, column_angle)
            shape = translate_fn(
                shape,
                [
                    -(column - config.centercol) * column_x_delta_actual,
                    0,
                    column_z_delta,
                ],
            )
            shape = translate_fn(shape, column_offset(column))

        elif column_style == "fixed":
            shape = rotate_y_fn(shape, config.fixed_angles[column])
            shape = translate_fn(
                shape, [config.fixed_x[column], 0, config.fixed_z[column]]
            )
            shape = translate_fn(shape, [0, 0, -(row_radius + config.fixed_z[column])])
            shape = rotate_x_fn(shape, config.alpha * (centerrow - row))
            shape = translate_fn(shape, [0, 0, row_radius + config.fixed_z[column]])
            shape = rotate_y_fn(shape, config.fixed_tenting)
            shape = translate_fn(shape, [0, column_offset(column)[1], 0])

        else:
            shape = translate_fn(shape, [offset_for_column, 0, -row_radius])
            shape = rotate_x_fn(shape, config.alpha * (centerrow - row))
            shape = translate_fn(shape, [0, 0, row_radius])
            shape = translate_fn(shape, [0, 0, -column_radius])
            shape = rotate_y_fn(shape, column_angle)
            shape = translate_fn(shape, [0, 0, column_radius])
            shape = translate_fn(shape, column_offset(column))

        shape = rotate_y_fn(shape, config.tenting_angle)
        shape = translate_fn(shape, [0, 0, config.keyboard_z_offset])

        return shape

    def valid_key(column, row):
        if config.full_last_rows:
            return (
                (not (column in [0, 1, 2]))
                or (not row == lastrow)
                and not (column == 0 and row == 3)
            )

        return (column in [3, 4]) or (not row == lastrow)

    def x_rot(shape, angle):
        # debugprint('x_rot()')
        return engine.rotate(shape, [rad2deg(angle), 0, 0])

    def y_rot(shape, angle):
        # debugprint('y_rot()')
        return engine.rotate(shape, [0, rad2deg(angle), 0])

    def key_place(shape, column, row):
        debugprint("key_place()")
        return apply_key_geometry(shape, engine.translate, x_rot, y_rot, column, row)

    def add_translate(shape, xyz):
        debugprint("add_translate()")
        vals = []
        for i in range(len(shape)):
            vals.append(shape[i] + xyz[i])
        return vals

    def key_position(position, column, row):
        debugprint("key_position()")
        return apply_key_geometry(
            position, add_translate, rotate_around_x, rotate_around_y, column, row
        )

    def key_holes(side="right"):
        debugprint("key_holes()")
        # hole = single_plate()
        holes = []
        for column in range(1, config.ncols):
            for row in range(config.nrows):
                if valid_key(column, row):
                    holes.append(key_place(single_plate(side=side), column, row))

        # inner column
        for row in range(3):
            holes.append(key_place(single_plate(side=side), 0, row))

        shape = engine.union(holes)

        return shape

    def caps():
        caps = None
        for column in range(config.ncols):
            for row in range(config.nrows):
                if valid_key(column, row):
                    size = 1
                    if config.pinky_1_5U and column == lastcol:
                        if row >= config.first_1_5U_row and row <= config.last_1_5U_row:
                            size = 1.5
                    if caps is None:
                        caps = key_place(sa_cap(size), column, row)
                    else:
                        caps = engine.add([caps, key_place(sa_cap(size), column, row)])

        return caps

    ####################
    ## Web Connectors ##
    ####################

    def web_post():
        debugprint("web_post()")
        post = engine.box(config.post_size, config.post_size, config.web_thickness)
        post = engine.translate(
            post, (0, 0, config.plate_thickness - (config.web_thickness / 2))
        )
        return post

    def web_post_tr(wide=False):
        if wide:
            w_divide = 1.2
        else:
            w_divide = 2.0

        return engine.translate(
            web_post(),
            (
                (mount_width / w_divide) - config.post_adj,
                (mount_height / 2) - config.post_adj,
                0,
            ),
        )

    def web_post_tl(wide=False):
        if wide:
            w_divide = 1.2
        else:
            w_divide = 2.0
        return engine.translate(
            web_post(),
            (
                -(mount_width / w_divide) + config.post_adj,
                (mount_height / 2) - config.post_adj,
                0,
            ),
        )

    def web_post_bl(wide=False):
        if wide:
            w_divide = 1.2
        else:
            w_divide = 2.0
        return engine.translate(
            web_post(),
            (
                -(mount_width / w_divide) + config.post_adj,
                -(mount_height / 2) + config.post_adj,
                0,
            ),
        )

    def web_post_br(wide=False):
        if wide:
            w_divide = 1.2
        else:
            w_divide = 2.0
        return engine.translate(
            web_post(),
            (
                (mount_width / w_divide) - config.post_adj,
                -(mount_height / 2) + config.post_adj,
                0,
            ),
        )

    def get_torow(column):
        torow = lastrow
        if config.full_last_rows:
            torow = lastrow + 1
        if column in [1, 2]:
            torow = lastrow
        elif column == 0:
            torow = cornerrow
        return torow

    def connectors():
        debugprint("connectors()")
        hulls = []
        for column in range(config.ncols - 1):
            torow = get_torow(column)
            for row in range(torow):  # need to consider last_row?
                # for row in range(config.nrows):  # need to consider last_row?
                places = []
                places.append(key_place(web_post_tl(), column + 1, row))
                places.append(key_place(web_post_tr(), column, row))
                places.append(key_place(web_post_bl(), column + 1, row))
                places.append(key_place(web_post_br(), column, row))
                hulls.append(engine.triangle_hulls(places))

        for column in range(config.ncols):
            torow = get_torow(column)
            # for row in range(config.nrows-1):
            for row in range(torow - 1):
                places = []
                places.append(key_place(web_post_bl(), column, row))
                places.append(key_place(web_post_br(), column, row))
                places.append(key_place(web_post_tl(), column, row + 1))
                places.append(key_place(web_post_tr(), column, row + 1))
                hulls.append(engine.triangle_hulls(places))

        for column in range(config.ncols - 1):
            torow = get_torow(column)
            # for row in range(config.nrows-1):  # need to consider last_row?
            for row in range(torow - 1):  # need to consider last_row?
                places = []
                places.append(key_place(web_post_br(), column, row))
                places.append(key_place(web_post_tr(), column, row + 1))
                places.append(key_place(web_post_bl(), column + 1, row))
                places.append(key_place(web_post_tl(), column + 1, row + 1))
                hulls.append(engine.triangle_hulls(places))

        # Connectors between outer column and right wall when 1.5u keys are used
        if config.pinky_1_5U:
            column = lastcol

            # row connection
            for row in range(config.first_1_5U_row, config.last_1_5U_row + 1):
                places = []
                places.append(key_place(web_post_tr(), column, row))
                places.append(key_place(web_post_tr(True), column, row))
                places.append(key_place(web_post_br(), column, row))
                places.append(key_place(web_post_br(True), column, row))
                hulls.append(engine.triangle_hulls(places))

            # column connection
            for row in range(config.first_1_5U_row, config.last_1_5U_row):
                places = []
                places.append(key_place(web_post_br(), column, row))
                places.append(key_place(web_post_br(True), column, row))
                places.append(key_place(web_post_tr(), column, row + 1))
                places.append(key_place(web_post_tr(True), column, row + 1))
                hulls.append(engine.triangle_hulls(places))

            if config.last_1_5U_row != config.nrows:
                places = []
                row = config.last_1_5U_row
                places.append(key_place(web_post_br(), column, row))
                places.append(key_place(web_post_br(True), column, row))
                places.append(key_place(web_post_tr(), column, row + 1))
                hulls.append(engine.triangle_hulls(places))

        # # inner connectors
        # for column in range(0, 1):
        #     for row in range(0, 3):  # need to consider last_row?
        #         # for row in range(config.nrows):  # need to consider last_row?
        #         places = []
        #         places.append(key_place(web_post_tl(), column + 1, row))
        #         places.append(key_place(web_post_tr(), column, row))
        #         places.append(key_place(web_post_bl(), column + 1, row))
        #         places.append(key_place(web_post_br(), column, row))
        #         hulls.append(engine.triangle_hulls(places))

        # for row in range(cornerrow):
        #     places = []
        #     places.append(key_place(web_post_bl(), column, row))
        #     places.append(key_place(web_post_br(), column, row))
        #     places.append(key_place(web_post_tl(), column, row + 1))
        #     places.append(key_place(web_post_tr(), column, row + 1))
        #     hulls.append(engine.triangle_hulls(places))

        # for column in range(0, config.ncols - 1):
        #     for row in range(0, 2):  # need to consider last_row?
        #         places = []
        #         places.append(key_place(web_post_br(), column, row))
        #         places.append(key_place(web_post_tr(), column, row + 1))
        #         places.append(key_place(web_post_bl(), column + 1, row))
        #         places.append(key_place(web_post_tl(), column + 1, row + 1))
        #         hulls.append(engine.triangle_hulls(places))

        return engine.union(hulls)

    ############
    ## Thumbs ##
    ############

    def adjustable_plate_size(Usize=1.5):
        return (Usize * config.sa_length - mount_height) / 2

    def adjustable_plate_half(Usize=1.5):
        debugprint("double_plate()")
        adjustable_plate_height = adjustable_plate_size(Usize)
        top_plate = engine.box(
            mount_width, adjustable_plate_height, config.web_thickness
        )
        top_plate = engine.translate(
            top_plate,
            [
                0,
                (adjustable_plate_height + mount_height) / 2,
                config.plate_thickness - (config.web_thickness / 2),
            ],
        )
        return top_plate

    def adjustable_plate(Usize=1.5):
        debugprint("double_plate()")
        top_plate = adjustable_plate_half(Usize)
        return engine.union((top_plate, engine.mirror(top_plate, "XZ")))

    def double_plate_half():
        debugprint("double_plate()")
        top_plate = engine.box(mount_width, double_plate_height, config.web_thickness)
        top_plate = engine.translate(
            top_plate,
            [
                0,
                (double_plate_height + mount_height) / 2,
                config.plate_thickness - (config.web_thickness / 2),
            ],
        )
        return top_plate

    def double_plate():
        debugprint("double_plate()")
        top_plate = double_plate_half()
        return engine.union((top_plate, engine.mirror(top_plate, "XZ")))

    ############################
    # MINI THUMB CLUSTER
    ############################

    ############################
    # MINIDOX (3-key) THUMB CLUSTER
    ############################

    ############################
    # Carbonfet THUMB CLUSTER
    ############################

    ############################
    # Wilder Trackball (Ball + 4-key) THUMB CLUSTER
    ############################

    ############################
    # CJ TRACKBALL THUMB CLUSTER
    ############################

    # single_plate = the switch shape

    ##########
    ## Case ##
    ##########

    def left_key_position(row, direction, low_corner=False, side="right"):
        debugprint("left_key_position()")
        pos = np.array(
            key_position(
                [-mount_width * 0.5, direction * mount_height * 0.5, 0], 0, row
            )
        )
        if config.trackball_in_wall and (
            side == config.ball_side or config.ball_side == "both"
        ):
            if low_corner:
                y_offset = config.tbiw_left_wall_lower_y_offset
                z_offset = config.tbiw_left_wall_lower_z_offset
            else:
                y_offset = 0.0
                z_offset = 0.0

            return list(
                pos
                - np.array(
                    [
                        config.tbiw_left_wall_x_offset_override,
                        -y_offset,
                        config.tbiw_left_wall_z_offset_override + z_offset,
                    ]
                )
            )

        if low_corner:
            y_offset = config.left_wall_lower_y_offset
            z_offset = config.left_wall_lower_z_offset
        else:
            y_offset = 0.0
            z_offset = 0.0

        return list(
            pos
            - np.array(
                [
                    left_wall_x_row_offsets[row],
                    -y_offset,
                    config.left_wall_z_offset + z_offset,
                ]
            )
        )

    def left_key_place(shape, row, direction, low_corner=False, side="right"):
        debugprint("left_key_place()")
        pos = left_key_position(row, direction, low_corner=low_corner, side=side)
        return engine.translate(shape, pos)

    def wall_locate1(dx, dy):
        debugprint("wall_locate1()")
        return [dx * config.wall_thickness, dy * config.wall_thickness, -1]

    def wall_locate2(dx, dy):
        debugprint("wall_locate2()")
        return [
            dx * config.wall_x_offset,
            dy * config.wall_y_offset,
            -config.wall_z_offset,
        ]

    def wall_locate3(dx, dy, back=False):
        debugprint("wall_locate3()")
        if back:
            return [
                dx * (config.wall_x_offset + config.wall_base_x_thickness),
                dy * (config.wall_y_offset + config.wall_base_back_thickness),
                -config.wall_z_offset,
            ]
        else:
            return [
                dx * (config.wall_x_offset + config.wall_base_x_thickness),
                dy * (config.wall_y_offset + config.wall_base_y_thickness),
                -config.wall_z_offset,
            ]
        # return [
        #     dx * (wall_xy_offset + config.wall_thickness),
        #     dy * (wall_xy_offset + config.wall_thickness),
        #     -config.wall_z_offset,
        # ]

    def wall_brace(place1, dx1, dy1, post1, place2, dx2, dy2, post2, back=False):
        debugprint("wall_brace()")
        hulls = []

        hulls.append(place1(post1))
        hulls.append(place1(engine.translate(post1, wall_locate1(dx1, dy1))))
        hulls.append(place1(engine.translate(post1, wall_locate2(dx1, dy1))))
        hulls.append(place1(engine.translate(post1, wall_locate3(dx1, dy1, back))))

        hulls.append(place2(post2))
        hulls.append(place2(engine.translate(post2, wall_locate1(dx2, dy2))))
        hulls.append(place2(engine.translate(post2, wall_locate1(dx2, dy2))))
        hulls.append(place2(engine.translate(post2, wall_locate2(dx2, dy2))))
        hulls.append(place2(engine.translate(post2, wall_locate3(dx2, dy2, back))))
        shape1 = engine.hull_from_shapes(hulls)

        hulls = []
        hulls.append(place1(engine.translate(post1, wall_locate2(dx1, dy1))))
        hulls.append(place1(engine.translate(post1, wall_locate3(dx1, dy1, back))))
        hulls.append(place2(engine.translate(post2, wall_locate2(dx2, dy2))))
        hulls.append(place2(engine.translate(post2, wall_locate3(dx2, dy2, back))))
        shape2 = engine.bottom_hull(hulls)

        return engine.union([shape1, shape2])
        # return shape1

    def key_wall_brace(x1, y1, dx1, dy1, post1, x2, y2, dx2, dy2, post2, back=False):
        debugprint("key_wall_brace()")
        return wall_brace(
            (lambda shape: key_place(shape, x1, y1)),
            dx1,
            dy1,
            post1,
            (lambda shape: key_place(shape, x2, y2)),
            dx2,
            dy2,
            post2,
            back,
        )

    def back_wall():
        print("back_wall()")
        x = 0
        shape = engine.union(
            [
                key_wall_brace(
                    x, 0, 0, 1, web_post_tl(), x, 0, 0, 1, web_post_tr(), back=True
                )
            ]
        )
        for i in range(config.ncols - 1):
            x = i + 1
            shape = engine.union(
                [
                    shape,
                    key_wall_brace(
                        x, 0, 0, 1, web_post_tl(), x, 0, 0, 1, web_post_tr(), back=True
                    ),
                ]
            )
            shape = engine.union(
                [
                    shape,
                    key_wall_brace(
                        x,
                        0,
                        0,
                        1,
                        web_post_tl(),
                        x - 1,
                        0,
                        0,
                        1,
                        web_post_tr(),
                        back=True,
                    ),
                ]
            )
        # make the last column wider if using 1.5U
        wide = config.pinky_1_5U and config.first_1_5U_row == 0
        shape = engine.union(
            [
                shape,
                key_wall_brace(
                    lastcol,
                    0,
                    0,
                    1,
                    web_post_tr(),
                    lastcol,
                    0,
                    1,
                    0,
                    web_post_tr(wide),
                    back=True,
                ),
            ]
        )
        return shape

    def right_wall():
        print("right_wall()")

        torow = lastrow - 1

        if config.full_last_rows:
            torow = lastrow

        tocol = lastcol

        y = 0
        # make the last column wider if using 1.5U
        wide = config.pinky_1_5U and config.first_1_5U_row == 0
        shape = engine.union(
            [
                key_wall_brace(
                    tocol, y, 1, 0, web_post_tr(wide), tocol, y, 1, 0, web_post_br(wide)
                )
            ]
        )

        for i in range(torow):
            y = i + 1
            # decide whether to use wide connection to previous row
            prev_wide = wide
            wide = (
                config.pinky_1_5U
                and y > config.first_1_5U_row
                and y <= config.last_1_5U_row
            )

            shape = engine.union(
                [
                    shape,
                    key_wall_brace(
                        tocol,
                        y - 1,
                        1,
                        0,
                        web_post_br(prev_wide),
                        tocol,
                        y,
                        1,
                        0,
                        web_post_tr(wide),
                    ),
                ]
            )

            shape = engine.union(
                [
                    shape,
                    key_wall_brace(
                        tocol,
                        y,
                        1,
                        0,
                        web_post_tr(wide),
                        tocol,
                        y,
                        1,
                        0,
                        web_post_br(wide),
                    ),
                ]
            )
            # STRANGE PARTIAL OFFSET

        shape = engine.union(
            [
                shape,
                key_wall_brace(
                    lastcol,
                    torow,
                    0,
                    -1,
                    web_post_br(),
                    lastcol,
                    torow,
                    1,
                    0,
                    web_post_br(),
                ),
            ]
        )
        return shape

    def left_wall(side="right"):
        print("left_wall()")
        shape = engine.union(
            [
                wall_brace(
                    (lambda sh: key_place(sh, 0, 0)),
                    0,
                    1,
                    web_post_tl(),
                    (lambda sh: left_key_place(sh, 0, 1, side=side)),
                    0,
                    1,
                    web_post(),
                )
            ]
        )

        shape = engine.union(
            [
                shape,
                wall_brace(
                    (lambda sh: left_key_place(sh, 0, 1, side=side)),
                    0,
                    1,
                    web_post(),
                    (lambda sh: left_key_place(sh, 0, 1, side=side)),
                    -1,
                    0,
                    web_post(),
                ),
            ]
        )

        for i in range(lastrow - 1):
            y = i
            low = y == (lastrow - 1)
            temp_shape1 = wall_brace(
                (lambda sh: left_key_place(sh, y, 1, side=side)),
                -1,
                0,
                web_post(),
                (lambda sh: left_key_place(sh, y, -1, low_corner=low, side=side)),
                -1,
                0,
                web_post(),
            )
            temp_shape2 = engine.hull_from_shapes(
                (
                    key_place(web_post_tl(), 0, y),
                    key_place(web_post_bl(), 0, y),
                    left_key_place(web_post(), y, 1, side=side),
                    left_key_place(web_post(), y, -1, low_corner=low, side=side),
                )
            )
            shape = engine.union([shape, temp_shape1])
            shape = engine.union([shape, temp_shape2])

        for i in range(lastrow - 2):
            y = i + 1
            low = y == (lastrow - 1)
            temp_shape1 = wall_brace(
                (lambda sh: left_key_place(sh, y - 1, -1, side=side)),
                -1,
                0,
                web_post(),
                (lambda sh: left_key_place(sh, y, 1, side=side)),
                -1,
                0,
                web_post(),
            )
            temp_shape2 = engine.hull_from_shapes(
                (
                    key_place(web_post_tl(), 0, y),
                    key_place(web_post_bl(), 0, y - 1),
                    left_key_place(web_post(), y, 1, side=side),
                    left_key_place(web_post(), y - 1, -1, side=side),
                    left_key_place(web_post(), y - 1, -1, side=side),
                )
            )
            shape = engine.union([shape, temp_shape1])
            shape = engine.union([shape, temp_shape2])

        return shape

    def front_wall():
        print("front_wall()")

        torow = lastrow - 1
        if config.full_last_rows:
            torow = lastrow
        x = 4
        shape = engine.union(
            [
                key_wall_brace(
                    x, torow, 0, -1, web_post_bl(), x, torow, 0, -1, web_post_br()
                )
            ]
        )
        for i in range(1, config.ncols - 4):
            x = i + 4
            shape = engine.union(
                [
                    shape,
                    key_wall_brace(
                        x, torow, 0, -1, web_post_bl(), x, torow, 0, -1, web_post_br()
                    ),
                ]
            )
        for i in range(config.ncols - 5):
            x = i + 5
            shape = engine.union(
                [
                    shape,
                    key_wall_brace(
                        x,
                        torow,
                        0,
                        -1,
                        web_post_bl(),
                        x - 1,
                        torow,
                        0,
                        -1,
                        web_post_br(),
                    ),
                ]
            )

        return shape

    def case_walls(side="right"):
        print("case_walls()")
        return engine.union(
            [
                back_wall(),
                left_wall(side=side),
                right_wall(),
                front_wall(),
                cluster(side=side).walls(side=side),
                cluster(side=side).connection(side=side),
            ]
        )

    rj9_start = list(
        np.array([0, -3, 0])
        + np.array(
            key_position(
                list(
                    np.array(wall_locate3(0, 1)) + np.array([0, (mount_height / 2), 0])
                ),
                0,
                0,
            )
        )
    )

    rj9_position = (rj9_start[0], rj9_start[1], 11)

    def rj9_cube():
        debugprint("rj9_cube()")
        shape = engine.box(14.78, 13, 22.38)

        return shape

    def rj9_space():
        debugprint("rj9_space()")
        return engine.translate(rj9_cube(), rj9_position)

    def rj9_holder():
        print("rj9_holder()")
        shape = engine.union(
            [
                engine.translate(engine.box(10.78, 9, 18.38), (0, 2, 0)),
                engine.translate(engine.box(10.78, 13, 5), (0, 0, 5)),
            ]
        )
        shape = engine.difference(rj9_cube(), [shape])
        shape = engine.translate(shape, rj9_position)

        return shape

    usb_holder_position = key_position(
        list(np.array(wall_locate2(0, 1)) + np.array([0, (mount_height / 2), 0])), 1, 0
    )
    usb_holder_size = [6.5, 10.0, 13.6]
    usb_holder_thickness = 4

    def usb_holder():
        print("usb_holder()")
        shape = engine.box(
            usb_holder_size[0] + usb_holder_thickness,
            usb_holder_size[1],
            usb_holder_size[2] + usb_holder_thickness,
        )
        shape = engine.translate(
            shape,
            (
                usb_holder_position[0],
                usb_holder_position[1],
                (usb_holder_size[2] + usb_holder_thickness) / 2,
            ),
        )
        return shape

    def usb_holder_hole():
        debugprint("usb_holder_hole()")
        shape = engine.box(*usb_holder_size)
        shape = engine.translate(
            shape,
            (
                usb_holder_position[0],
                usb_holder_position[1],
                (usb_holder_size[2] + usb_holder_thickness) / 2,
            ),
        )
        return shape

    external_start = list(
        # np.array([0, -3, 0])
        np.array([config.external_holder_width / 2, 0, 0])
        + np.array(
            key_position(
                list(
                    np.array(wall_locate3(0, 1)) + np.array([0, (mount_height / 2), 0])
                ),
                0,
                0,
            )
        )
    )

    def external_mount_hole():
        print("external_mount_hole()")
        shape = engine.box(
            config.external_holder_width, 20.0, config.external_holder_height + 0.1
        )
        undercut = engine.box(
            config.external_holder_width + 8,
            10.0,
            config.external_holder_height + 8 + 0.1,
        )
        shape = engine.union([shape, engine.translate(undercut, (0, -5, 0))])

        shape = engine.translate(
            shape,
            (
                external_start[0] + config.external_holder_xoffset,
                external_start[1] + config.external_holder_yoffset,
                config.external_holder_height / 2 - 0.05,
            ),
        )
        return shape

    def generate_trackball(pos, rot, cluster):
        tb_t_offset = config.tb_socket_translation_offset
        tb_r_offset = config.tb_socket_rotation_offset

        if cluster is not None and cluster.has_btus():
            tb_t_offset = config.tb_btu_socket_translation_offset
            tb_r_offset = config.tb_btu_socket_rotation_offset

        precut = trackball_cutout()
        precut = engine.rotate(precut, tb_r_offset)
        precut = engine.translate(precut, tb_t_offset)
        precut = engine.rotate(precut, rot)
        precut = engine.translate(precut, pos)

        shape, cutout, sensor = trackball_socket(btus=cluster.has_btus())

        shape = engine.rotate(shape, tb_r_offset)
        shape = engine.translate(shape, tb_t_offset)
        shape = engine.rotate(shape, rot)
        shape = engine.translate(shape, pos)

        if cluster is not None:
            shape = cluster.get_extras(shape, pos)

        cutout = engine.rotate(cutout, tb_r_offset)
        cutout = engine.translate(cutout, tb_t_offset)
        # cutout = engine.rotate(cutout, config.tb_sensor_translation_offset)
        # cutout = engine.translate(cutout, config.tb_sensor_rotation_offset)
        cutout = engine.rotate(cutout, rot)
        cutout = engine.translate(cutout, pos)

        # Small adjustment due to line to line surface / minute numerical error issues
        # Creates small overlap to assist engines in union function later
        sensor = engine.rotate(sensor, tb_r_offset)
        sensor = engine.translate(sensor, tb_t_offset)
        # sensor = engine.rotate(sensor, config.tb_sensor_translation_offset)
        # sensor = engine.translate(sensor, config.tb_sensor_rotation_offset)
        sensor = engine.translate(sensor, (0, 0, 0.005))
        sensor = engine.rotate(sensor, rot)
        sensor = engine.translate(sensor, pos)

        ball = trackball_ball()
        ball = engine.rotate(ball, tb_r_offset)
        ball = engine.translate(ball, tb_t_offset)
        ball = engine.rotate(ball, rot)
        ball = engine.translate(ball, pos)

        # return precut, shape, cutout, ball
        return precut, shape, cutout, sensor, ball

    def generate_trackball_in_cluster(cluster):
        pos, rot = (
            cluster.position_rotation()
            if config.ball_side != "left"
            else left_cluster.position_rotation()
        )
        return generate_trackball(pos, rot, cluster)

    def tbiw_position_rotation():
        base_pt1 = key_position(
            list(
                np.array([-mount_width / 2, 0, 0])
                + np.array([0, (mount_height / 2), 0])
            ),
            0,
            cornerrow - config.tbiw_ball_center_row - 1,
        )
        base_pt2 = key_position(
            list(
                np.array([-mount_width / 2, 0, 0])
                + np.array([0, (mount_height / 2), 0])
            ),
            0,
            cornerrow - config.tbiw_ball_center_row + 1,
        )
        base_pt0 = key_position(
            list(
                np.array([-mount_width / 2, 0, 0])
                + np.array([0, (mount_height / 2), 0])
            ),
            0,
            cornerrow - config.tbiw_ball_center_row,
        )

        left_wall_x_offset = config.tbiw_left_wall_x_offset_override

        tbiw_mount_location_xyz = (
            (np.array(base_pt1) + np.array(base_pt2)) / 2.0
            + np.array(((-config.left_wall_x_offset / 2), 0, 0))
            + np.array(config.tbiw_translational_offset)
        )

        # tbiw_mount_location_xyz[2] = (config.oled_translation_offset[2] + base_pt0[2])/2

        angle_x = np.arctan2(base_pt1[2] - base_pt2[2], base_pt1[1] - base_pt2[1])
        angle_z = np.arctan2(base_pt1[0] - base_pt2[0], base_pt1[1] - base_pt2[1])
        tbiw_mount_rotation_xyz = (rad2deg(angle_x), 0, rad2deg(angle_z)) + np.array(
            config.tbiw_rotation_offset
        )

        return tbiw_mount_location_xyz, tbiw_mount_rotation_xyz

    def generate_trackball_in_wall():
        pos, rot = tbiw_position_rotation()
        return generate_trackball(pos, rot, None)

    def oled_position_rotation(side="right"):
        _oled_center_row = None
        if config.trackball_in_wall and (
            side == config.ball_side or config.ball_side == "both"
        ):
            _oled_center_row = config.tbiw_oled_center_row
            _oled_translation_offset = config.tbiw_oled_translation_offset
            _oled_rotation_offset = config.tbiw_oled_rotation_offset

        elif config.oled_center_row is not None:
            _oled_center_row = config.oled_center_row
            _oled_translation_offset = config.oled_translation_offset
            _oled_rotation_offset = config.oled_rotation_offset

        if _oled_center_row is not None:
            base_pt1 = key_position(
                list(
                    np.array([-mount_width / 2, 0, 0])
                    + np.array([0, (mount_height / 2), 0])
                ),
                0,
                _oled_center_row - 1,
            )
            base_pt2 = key_position(
                list(
                    np.array([-mount_width / 2, 0, 0])
                    + np.array([0, (mount_height / 2), 0])
                ),
                0,
                _oled_center_row + 1,
            )
            base_pt0 = key_position(
                list(
                    np.array([-mount_width / 2, 0, 0])
                    + np.array([0, (mount_height / 2), 0])
                ),
                0,
                _oled_center_row,
            )

            if config.trackball_in_wall and (
                side == config.ball_side or config.ball_side == "both"
            ):
                _left_wall_x_offset = config.tbiw_left_wall_x_offset_override
            else:
                _left_wall_x_offset = config.left_wall_x_offset

            oled_mount_location_xyz = (
                (np.array(base_pt1) + np.array(base_pt2)) / 2.0
                + np.array(((-_left_wall_x_offset / 2), 0, 0))
                + np.array(_oled_translation_offset)
            )
            config.oled_mount_location_xyz[2] = (
                config.oled_mount_location_xyz[2] + base_pt0[2]
            ) / 2

            angle_x = np.arctan2(base_pt1[2] - base_pt2[2], base_pt1[1] - base_pt2[1])
            angle_z = np.arctan2(base_pt1[0] - base_pt2[0], base_pt1[1] - base_pt2[1])
            if config.trackball_in_wall and (
                side == config.ball_side or config.ball_side == "both"
            ):
                # oled_mount_rotation_xyz = (0, rad2deg(angle_x), -rad2deg(angle_z)-90) + np.array(config.oled_rotation_offset)
                # oled_mount_rotation_xyz = (rad2deg(angle_x)*.707, rad2deg(angle_x)*.707, -45) + np.array(config.oled_rotation_offset)
                oled_mount_rotation_xyz = (0, rad2deg(angle_x), -90) + np.array(
                    _oled_rotation_offset
                )
            else:
                oled_mount_rotation_xyz = (
                    rad2deg(angle_x),
                    0,
                    -rad2deg(angle_z),
                ) + np.array(_oled_rotation_offset)

        return config.oled_mount_location_xyz, config.oled_mount_rotation_xyz

    def oled_sliding_mount_frame(side="right"):
        mount_ext_width = config.oled_mount_width + 2 * config.oled_mount_rim
        mount_ext_height = (
            config.oled_mount_height
            + 2 * config.oled_edge_overlap_end
            + config.oled_edge_overlap_connector
            + config.oled_edge_overlap_clearance
            + 2 * config.oled_mount_rim
        )
        mount_ext_up_height = config.oled_mount_height + 2 * config.oled_mount_rim
        top_hole_start = (
            -mount_ext_height / 2.0
            + config.oled_mount_rim
            + config.oled_edge_overlap_end
            + config.oled_edge_overlap_connector
        )
        top_hole_length = config.oled_mount_height

        hole = engine.box(
            mount_ext_width, mount_ext_up_height, config.oled_mount_cut_depth + 0.01
        )
        hole = engine.translate(hole, (0.0, top_hole_start + top_hole_length / 2, 0.0))

        hole_down = engine.box(
            mount_ext_width,
            mount_ext_height,
            config.oled_mount_depth + config.oled_mount_cut_depth / 2,
        )
        hole_down = engine.translate(
            hole_down, (0.0, 0.0, -config.oled_mount_cut_depth / 4)
        )
        hole = engine.union([hole, hole_down])

        shape = engine.box(mount_ext_width, mount_ext_height, config.oled_mount_depth)

        conn_hole_start = -mount_ext_height / 2.0 + config.oled_mount_rim
        conn_hole_length = (
            config.oled_edge_overlap_end
            + config.oled_edge_overlap_connector
            + config.oled_edge_overlap_clearance
            + config.oled_thickness
        )
        conn_hole = engine.box(
            config.oled_mount_width, conn_hole_length + 0.01, config.oled_mount_depth
        )
        conn_hole = engine.translate(
            conn_hole,
            (
                0,
                conn_hole_start + conn_hole_length / 2,
                -config.oled_edge_overlap_thickness,
            ),
        )

        end_hole_length = (
            config.oled_edge_overlap_end + config.oled_edge_overlap_clearance
        )
        end_hole_start = (
            mount_ext_height / 2.0 - config.oled_mount_rim - end_hole_length
        )
        end_hole = engine.box(
            config.oled_mount_width, end_hole_length + 0.01, config.oled_mount_depth
        )
        end_hole = engine.translate(
            end_hole,
            (
                0,
                end_hole_start + end_hole_length / 2,
                -config.oled_edge_overlap_thickness,
            ),
        )

        top_hole_start = (
            -mount_ext_height / 2.0
            + config.oled_mount_rim
            + config.oled_edge_overlap_end
            + config.oled_edge_overlap_connector
        )
        top_hole_length = config.oled_mount_height
        top_hole = engine.box(
            config.oled_mount_width,
            top_hole_length,
            config.oled_edge_overlap_thickness
            + config.oled_thickness
            - config.oled_edge_chamfer,
        )
        top_hole = engine.translate(
            top_hole,
            (
                0,
                top_hole_start + top_hole_length / 2,
                (
                    config.oled_mount_depth
                    - config.oled_edge_overlap_thickness
                    - config.oled_thickness
                    - config.oled_edge_chamfer
                )
                / 2.0,
            ),
        )

        top_chamfer_1 = engine.box(config.oled_mount_width, top_hole_length, 0.01)
        top_chamfer_2 = engine.box(
            config.oled_mount_width + 2 * config.oled_edge_chamfer,
            top_hole_length + 2 * config.oled_edge_chamfer,
            0.01,
        )
        top_chamfer_1 = engine.translate(
            top_chamfer_1, (0, 0, -config.oled_edge_chamfer - 0.05)
        )

        top_chamfer_1 = engine.hull_from_shapes([top_chamfer_1, top_chamfer_2])

        top_chamfer_1 = engine.translate(
            top_chamfer_1,
            (
                0,
                top_hole_start + top_hole_length / 2,
                config.oled_mount_depth / 2.0 + 0.05,
            ),
        )

        top_hole = engine.union([top_hole, top_chamfer_1])

        shape = engine.difference(shape, [conn_hole, top_hole, end_hole])

        config.oled_mount_location_xyz, oled_mount_rotation_xyz = (
            oled_position_rotation(side=side)
        )

        shape = engine.rotate(shape, config.oled_mount_rotation_xyz)
        shape = engine.translate(
            shape,
            (
                config.oled_mount_location_xyz[0],
                config.oled_mount_location_xyz[1],
                config.oled_mount_location_xyz[2],
            ),
        )

        hole = engine.rotate(hole, config.oled_mount_rotation_xyz)
        hole = engine.translate(
            hole,
            (
                config.oled_mount_location_xyz[0],
                config.oled_mount_location_xyz[1],
                config.oled_mount_location_xyz[2],
            ),
        )
        return hole, shape

    def oled_clip_mount_frame(side="right"):
        mount_ext_width = config.oled_mount_width + 2 * config.oled_mount_rim
        mount_ext_height = (
            config.oled_mount_height
            + 2 * config.oled_clip_thickness
            + 2 * config.oled_clip_undercut
            + 2 * config.oled_clip_overhang
            + 2 * config.oled_mount_rim
        )
        hole = engine.box(
            mount_ext_width, mount_ext_height, config.oled_mount_cut_depth + 0.01
        )

        shape = engine.box(mount_ext_width, mount_ext_height, config.oled_mount_depth)
        shape = engine.difference(
            shape,
            [
                engine.box(
                    config.oled_mount_width,
                    config.oled_mount_height,
                    config.oled_mount_depth + 0.1,
                )
            ],
        )

        clip_slot = engine.box(
            config.oled_clip_width + 2 * config.oled_clip_width_clearance,
            config.oled_mount_height
            + 2 * config.oled_clip_thickness
            + 2 * config.oled_clip_overhang,
            config.oled_mount_depth + 0.1,
        )

        shape = engine.difference(shape, [clip_slot])

        clip_undercut = engine.box(
            config.oled_clip_width + 2 * config.oled_clip_width_clearance,
            config.oled_mount_height
            + 2 * config.oled_clip_thickness
            + 2 * config.oled_clip_overhang
            + 2 * config.oled_clip_undercut,
            config.oled_mount_depth + 0.1,
        )

        clip_undercut = engine.translate(
            config.clip_undercut, (0.0, 0.0, config.oled_clip_undercut_thickness)
        )
        shape = engine.difference(shape, [config.clip_undercut])

        plate = engine.box(
            config.oled_mount_width + 0.1,
            config.oled_mount_height - 2 * config.oled_mount_connector_hole,
            config.oled_mount_depth - config.oled_thickness,
        )
        plate = engine.translate(plate, (0.0, 0.0, -config.oled_thickness / 2.0))
        shape = engine.union([shape, plate])

        config.oled_mount_location_xyz, oled_mount_rotation_xyz = (
            oled_position_rotation(side=side)
        )

        shape = engine.rotate(shape, config.oled_mount_rotation_xyz)
        shape = engine.translate(
            shape,
            (
                config.oled_mount_location_xyz[0],
                config.oled_mount_location_xyz[1],
                config.oled_mount_location_xyz[2],
            ),
        )

        hole = engine.rotate(hole, config.oled_mount_rotation_xyz)
        hole = engine.translate(
            hole,
            (
                config.oled_mount_location_xyz[0],
                config.oled_mount_location_xyz[1],
                config.oled_mount_location_xyz[2],
            ),
        )

        return hole, shape

    def oled_clip():
        mount_ext_width = config.oled_mount_width + 2 * config.oled_mount_rim
        mount_ext_height = (
            config.oled_mount_height
            + 2 * config.oled_clip_thickness
            + 2 * config.oled_clip_overhang
            + 2 * config.oled_clip_undercut
            + 2 * config.oled_mount_rim
        )

        oled_leg_depth = config.oled_mount_depth + config.oled_clip_z_gap

        shape = engine.box(
            mount_ext_width - 0.1,
            mount_ext_height - 0.1,
            config.oled_mount_bezel_thickness,
        )
        shape = engine.translate(
            shape, (0.0, 0.0, config.oled_mount_bezel_thickness / 2.0)
        )

        hole_1 = engine.box(
            config.oled_screen_width + 2 * config.oled_mount_bezel_chamfer,
            config.oled_screen_length + 2 * config.oled_mount_bezel_chamfer,
            0.01,
        )
        hole_2 = engine.box(
            config.oled_screen_width,
            config.oled_screen_length,
            2.05 * config.oled_mount_bezel_thickness,
        )
        hole = engine.hull_from_shapes([hole_1, hole_2])

        shape = engine.difference(
            shape,
            [engine.translate(hole, (0.0, 0.0, config.oled_mount_bezel_thickness))],
        )

        clip_leg = engine.box(
            config.oled_clip_width, config.oled_clip_thickness, oled_leg_depth
        )
        clip_leg = engine.translate(
            clip_leg,
            (
                0.0,
                0.0,
                # (config.oled_mount_height+2*config.oled_clip_overhang+config.oled_clip_thickness)/2,
                -oled_leg_depth / 2.0,
            ),
        )

        latch_1 = engine.box(
            config.oled_clip_width,
            config.oled_clip_overhang + config.oled_clip_thickness,
            0.01,
        )
        latch_2 = engine.box(
            config.oled_clip_width,
            config.oled_clip_thickness / 2,
            config.oled_clip_extension,
        )
        latch_2 = engine.translate(
            latch_2,
            (
                0.0,
                -(
                    -config.oled_clip_thickness / 2
                    + config.oled_clip_thickness
                    + config.oled_clip_overhang
                )
                / 2,
                -config.oled_clip_extension / 2,
            ),
        )
        latch = engine.hull_from_shapes([latch_1, latch_2])
        latch = engine.translate(
            latch, (0.0, config.oled_clip_overhang / 2, -oled_leg_depth)
        )

        clip_leg = engine.union([clip_leg, latch])

        clip_leg = engine.translate(
            clip_leg,
            (
                0.0,
                (
                    config.oled_mount_height
                    + 2 * config.oled_clip_overhang
                    + config.oled_clip_thickness
                )
                / 2
                - config.oled_clip_y_gap,
                0.0,
            ),
        )

        shape = engine.union([shape, clip_leg, engine.mirror(clip_leg, "XZ")])

        return shape

    def oled_undercut_mount_frame(side="right"):
        mount_ext_width = config.oled_mount_width + 2 * config.oled_mount_rim
        mount_ext_height = config.oled_mount_height + 2 * config.oled_mount_rim
        hole = engine.box(
            mount_ext_width, mount_ext_height, config.oled_mount_cut_depth + 0.01
        )

        shape = engine.box(mount_ext_width, mount_ext_height, config.oled_mount_depth)
        shape = engine.difference(
            shape,
            [
                engine.box(
                    config.oled_mount_width,
                    config.oled_mount_height,
                    config.oled_mount_depth + 0.1,
                )
            ],
        )
        undercut = engine.box(
            config.oled_mount_width + 2 * config.oled_mount_undercut,
            config.oled_mount_height + 2 * config.oled_mount_undercut,
            config.oled_mount_depth,
        )
        undercut = engine.translate(
            undercut, (0.0, 0.0, -config.oled_mount_undercut_thickness)
        )
        shape = engine.difference(shape, [undercut])

        config.oled_mount_location_xyz, oled_mount_rotation_xyz = (
            oled_position_rotation(side=side)
        )

        shape = engine.rotate(shape, config.oled_mount_rotation_xyz)
        shape = engine.translate(
            shape,
            (
                config.oled_mount_location_xyz[0],
                config.oled_mount_location_xyz[1],
                config.oled_mount_location_xyz[2],
            ),
        )

        hole = engine.rotate(hole, config.oled_mount_rotation_xyz)
        hole = engine.translate(
            hole,
            (
                config.oled_mount_location_xyz[0],
                config.oled_mount_location_xyz[1],
                config.oled_mount_location_xyz[2],
            ),
        )

        return hole, shape

    def teensy_holder():
        print("teensy_holder()")
        teensy_top_xy = key_position(wall_locate3(-1, 0), 0, centerrow - 1)
        teensy_bot_xy = key_position(wall_locate3(-1, 0), 0, centerrow + 1)
        teensy_holder_length = teensy_top_xy[1] - teensy_bot_xy[1]
        teensy_holder_offset = -teensy_holder_length / 2
        teensy_holder_top_offset = (teensy_holder_top_length / 2) - teensy_holder_length

        s1 = engine.box(3, teensy_holder_length, 6 + teensy_width)
        s1 = engine.translate(s1, [1.5, teensy_holder_offset, 0])

        s2 = engine.box(teensy_pcb_thickness, teensy_holder_length, 3)
        s2 = engine.translate(
            s2,
            (
                (teensy_pcb_thickness / 2) + 3,
                teensy_holder_offset,
                -1.5 - (teensy_width / 2),
            ),
        )

        s3 = engine.box(teensy_pcb_thickness, teensy_holder_top_length, 3)
        s3 = engine.translate(
            s3,
            [
                (teensy_pcb_thickness / 2) + 3,
                teensy_holder_top_offset,
                1.5 + (teensy_width / 2),
            ],
        )

        s4 = engine.box(4, teensy_holder_top_length, 4)
        s4 = engine.translate(
            s4,
            [
                teensy_pcb_thickness + 5,
                teensy_holder_top_offset,
                1 + (teensy_width / 2),
            ],
        )

        shape = engine.union((s1, s2, s3, s4))

        shape = engine.translate(shape, [-teensy_holder_width, 0, 0])
        shape = engine.translate(shape, [-1.4, 0, 0])
        shape = engine.translate(
            shape, [teensy_top_xy[0], teensy_top_xy[1] - 1, (6 + teensy_width) / 2]
        )

        return shape

    def screw_insert_shape(bottom_radius, top_radius, height, for_pcb=False):
        debugprint("screw_insert_shape()")
        translation = (0, 0, 0) if for_pcb else (0, 0, -height / 2)
        if bottom_radius == top_radius:
            shape = engine.translate(
                engine.cylinder(radius=bottom_radius, height=height), translation
            )
        else:
            shape = engine.translate(
                engine.cone(r1=bottom_radius, r2=top_radius, height=height), translation
            )

        if not for_pcb:
            shape = engine.union(
                (
                    shape,
                    engine.translate(engine.sphere(top_radius), translation),
                )
            )
        return shape

    def screw_insert(
        column, row, bottom_radius, top_radius, height, side="right", for_pcb=False
    ):
        debugprint("screw_insert()")
        shift_right = column == lastcol
        shift_left = column == 0
        shift_up = (not (shift_right or shift_left)) and (row == 0)
        shift_down = (not (shift_right or shift_left)) and (row >= lastrow)

        if config.screws_offset == "INSIDE":
            # debugprint('Shift Inside')
            shift_left_adjust = config.wall_base_x_thickness
            shift_right_adjust = -config.wall_base_x_thickness / 3
            shift_down_adjust = -config.wall_base_y_thickness / 2
            shift_up_adjust = -config.wall_base_y_thickness / 3

        elif config.screws_offset == "OUTSIDE":
            debugprint("Shift Outside")
            shift_left_adjust = 0
            shift_right_adjust = config.wall_base_x_thickness / 2
            shift_down_adjust = config.wall_base_y_thickness * 2 / 3
            shift_up_adjust = config.wall_base_y_thickness * 2 / 3

        else:
            # debugprint('Shift Origin')
            shift_left_adjust = 0
            shift_right_adjust = 0
            shift_down_adjust = 0
            shift_up_adjust = 0

        if shift_up:
            position = key_position(
                list(
                    np.array(wall_locate2(0, 1))
                    + np.array([0, (mount_height / 2) + shift_up_adjust, 0])
                ),
                column,
                row,
            )
        elif shift_down:
            position = key_position(
                list(
                    np.array(wall_locate2(0, -1))
                    - np.array([0, (mount_height / 2) + shift_down_adjust, 0])
                ),
                column,
                row,
            )
        elif shift_left:
            position = list(
                np.array(left_key_position(row, 0, side=side))
                + np.array(wall_locate3(-1, 0))
                + np.array((shift_left_adjust, 0, 0))
            )
        else:
            position = key_position(
                list(
                    np.array(wall_locate2(1, 0))
                    + np.array([(mount_height / 2), 0, 0])
                    + np.array((shift_right_adjust, 0, 0))
                ),
                column,
                row,
            )
        shape = screw_insert_shape(bottom_radius, top_radius, height, for_pcb=for_pcb)
        shape = engine.translate(shape, [position[0], position[1], height / 2])

        return shape

    def screw_insert_thumb(bottom_radius, top_radius, height, side="right"):
        position = cluster(side).screw_positions()

        shape = screw_insert_shape(bottom_radius, top_radius, height)
        shape = engine.translate(shape, [position[0], position[1], height / 2])
        return shape

    def screw_insert_all_shapes(
        bottom_radius, top_radius, height, offset=0, side="right"
    ):
        print("screw_insert_all_shapes()")
        pinky_offset = 7.5 if config.pinky_1_5U else 0
        thumbcluster_offset_x = 0 if side == "right" else 5
        thumbcluster_offset_y = 0 if side == "right" else 4

        shape = (
            engine.translate(
                screw_insert(0, 0, bottom_radius, top_radius, height, side=side),
                (0, 0, offset),
            ),  # rear left
            engine.translate(
                screw_insert(
                    0, lastrow - 2, bottom_radius, top_radius, height, side=side
                ),
                (10 + thumbcluster_offset_x, -20 + thumbcluster_offset_y, offset),
            ),  # front left
            engine.translate(
                screw_insert(4, lastrow, bottom_radius, top_radius, height, side=side),
                (0, 0, offset),
            ),  # front middle
            engine.translate(
                screw_insert(3, 0, bottom_radius, top_radius, height, side=side),
                (0, 0, offset),
            ),  # rear middle
            engine.translate(
                screw_insert(lastcol, 0, bottom_radius, top_radius, height, side=side),
                (pinky_offset, 0, offset),
            ),  # rear right
            engine.translate(
                screw_insert(
                    lastcol, lastrow - 1, bottom_radius, top_radius, height, side=side
                ),
                (-2 + pinky_offset, -6, offset),
            ),  # front right # TODO CONFIGURE IN JSON
            engine.translate(
                screw_insert_thumb(bottom_radius, top_radius, height, side),
                (0, 0, offset),
            ),  # thumb cluster
        )

        return shape

    def screw_insert_holes(side="right"):
        return screw_insert_all_shapes(
            config.screw_insert_bottom_radius,
            config.screw_insert_top_radius,
            config.screw_insert_height + 0.02,
            offset=-0.01,
            side=side,
        )

    def screw_insert_outers(side="right"):
        return screw_insert_all_shapes(
            config.screw_insert_bottom_radius + 1.6,
            config.screw_insert_top_radius + 1.6,
            config.screw_insert_height + 1.5,
            side=side,
        )

    def pcb_screw_insert_all_shapes(
        bottom_radius, top_radius, height, offset=0, side="right"
    ):
        offset_x = 30
        offset_y = -18
        shape = (
            engine.translate(
                screw_insert(
                    0,
                    lastrow - 2,
                    bottom_radius,
                    top_radius,
                    height,
                    side=side,
                    for_pcb=True,
                ),
                (offset_x, offset_y, offset),
            ),
            engine.translate(
                screw_insert(
                    0,
                    lastrow - 2,
                    bottom_radius,
                    top_radius,
                    height,
                    side=side,
                    for_pcb=True,
                ),
                (offset_x + config.pcb_size, offset_y, offset),
            ),
            engine.translate(
                screw_insert(
                    0,
                    lastrow - 2,
                    bottom_radius,
                    top_radius,
                    height,
                    side=side,
                    for_pcb=True,
                ),
                (offset_x, offset_y + config.pcb_size, offset),
            ),
            engine.translate(
                screw_insert(
                    0,
                    lastrow - 2,
                    bottom_radius,
                    top_radius,
                    height,
                    side=side,
                    for_pcb=True,
                ),
                (offset_x + config.pcb_size, offset_y + config.pcb_size, offset),
            ),
        )
        return engine.union(shape)

    def pcb_screw_insert(side="right"):
        print("pcb_screw_insert()")
        pcb_screw_insert_radius = config.pcb_screw_insert_diameter / 2
        outer = pcb_screw_insert_all_shapes(
            pcb_screw_insert_radius + 1.5,
            pcb_screw_insert_radius + 1.5,
            config.pcb_screw_insert_height,
            side=side,
        )
        holes = engine.translate(
            pcb_screw_insert_all_shapes(
                pcb_screw_insert_radius, pcb_screw_insert_radius, 350, side=side
            ),
            [0, 0, -10],
        )
        shape = engine.difference(outer, [holes])
        return shape

    def screw_insert_screw_holes(side="right"):
        return screw_insert_all_shapes(1.7, 1.7, 350, side=side)

    def wire_post(direction, offset):
        debugprint("wire_post()")
        s1 = engine.box(
            config.wire_post_diameter,
            config.wire_post_diameter,
            config.wire_post_height,
        )
        s1 = engine.translate(s1, [0, -config.wire_post_diameter * 0.5 * direction, 0])

        s2 = engine.box(
            config.wire_post_diameter,
            config.wire_post_overhang,
            config.wire_post_diameter,
        )
        s2 = engine.translate(
            s2,
            [
                0,
                -config.wire_post_overhang * 0.5 * direction,
                -config.wire_post_height / 2,
            ],
        )

        shape = engine.union((s1, s2))
        shape = engine.translate(
            shape, [0, -offset, (-config.wire_post_height / 2) + 3]
        )
        shape = engine.rotate(shape, [-config.alpha / 2, 0, 0])
        shape = engine.translate(shape, (3, -mount_height / 2, 0))

        return shape

    # not referenced?  WIP?
    # def wire_posts():
    #     debugprint('wire_posts()')
    #     shape = current_cluster.ml_place(wire_post(1, 0).translate([-5, 0, -2]))
    #     shape = engine.union([shape, current_cluster.ml_place(wire_post(-1, 6).translate([0, 0, -2.5]))])
    #     shape = engine.union([shape, current_cluster.ml_place(wire_post(1, 0).translate([5, 0, -2]))])
    #
    #     for column in range(lastcol):
    #         for row in range(lastrow - 1):
    #             shape = engine.union([
    #                 shape,
    #                 key_place(wire_post(1, 0).translate([-5, 0, 0]), column, row),
    #                 key_place(wire_post(-1, 6).translate([0, 0, 0]), column, row),
    #                 key_place(wire_post(1, 0).translate([5, 0, 0]), column, row),
    #             ])
    #     return shape

    def model_side(side="right"):
        print("model_side()" + side)
        shape = engine.union([key_holes(side=side)])
        if debug_exports:
            engine.export_file(
                shape=shape, fname=path.join(r"..", "things", r"debug_key_plates")
            )
        connector_shape = connectors()
        shape = engine.union([shape, connector_shape])
        if debug_exports:
            engine.export_file(
                shape=shape, fname=path.join(r"..", "things", r"debug_connector_shape")
            )
        thumb_shape = cluster(side).thumb(side=side)
        if debug_exports:
            engine.export_file(
                shape=thumb_shape,
                fname=path.join(r"..", "things", r"debug_thumb_shape"),
            )
        shape = engine.union([shape, thumb_shape])
        thumb_connector_shape = cluster(side).thumb_connectors(side=side)
        shape = engine.union([shape, thumb_connector_shape])
        if debug_exports:
            engine.export_file(
                shape=shape,
                fname=path.join(r"..", "things", r"debug_thumb_connector_shape"),
            )
        walls_shape = case_walls(side=side)
        if debug_exports:
            engine.export_file(
                shape=walls_shape,
                fname=path.join(r"..", "things", r"debug_walls_shape"),
            )
        s2 = engine.union([walls_shape])
        s2 = engine.union([s2, *screw_insert_outers(side=side)])

        if config.controller_mount_type in ["RJ9_USB_TEENSY", "USB_TEENSY"]:
            s2 = engine.union([s2, teensy_holder()])

        if config.controller_mount_type in [
            "RJ9_USB_TEENSY",
            "RJ9_USB_WALL",
            "USB_WALL",
            "USB_TEENSY",
        ]:
            s2 = engine.union([s2, usb_holder()])
            s2 = engine.difference(s2, [usb_holder_hole()])

        if config.controller_mount_type in ["RJ9_USB_TEENSY", "RJ9_USB_WALL"]:
            s2 = engine.difference(s2, [rj9_space()])

        if config.controller_mount_type in ["EXTERNAL"]:
            s2 = engine.difference(s2, [external_mount_hole()])

        if config.controller_mount_type in ["None"]:
            0  # do nothing, only here to expressly state inaction.

        s2 = engine.difference(s2, [engine.union(screw_insert_holes(side=side))])
        shape = engine.union([shape, s2])

        if config.controller_mount_type in ["RJ9_USB_TEENSY", "RJ9_USB_WALL"]:
            shape = engine.union([shape, rj9_holder()])

        if config.oled_mount_type == "UNDERCUT":
            hole, frame = oled_undercut_mount_frame(side=side)
            shape = engine.difference(shape, [hole])
            shape = engine.union([shape, frame])

        elif config.oled_mount_type == "SLIDING":
            hole, frame = oled_sliding_mount_frame(side=side)
            shape = engine.difference(shape, [hole])
            shape = engine.union([shape, frame])

        elif config.oled_mount_type == "CLIP":
            hole, frame = oled_clip_mount_frame(side=side)
            shape = engine.difference(shape, [hole])
            shape = engine.union([shape, frame])

        if config.trackball_in_wall and (
            side == config.ball_side or config.ball_side == "both"
        ):
            tbprecut, tb, tbcutout, sensor, ball = generate_trackball_in_wall()

            shape = engine.difference(shape, [tbprecut])
            # engine.export_file(shape=shape, fname=path.join(save_path, config.config_name + r"_test_1"))
            shape = engine.union([shape, tb])
            # engine.export_file(shape=shape, fname=path.join(save_path, config.config_name + r"_test_2"))
            shape = engine.difference(shape, [tbcutout])
            # engine.export_file(shape=shape, fname=path.join(save_path, config.config_name + r"_test_3a"))
            # engine.export_file(shape=engine.add([shape, sensor]), fname=path.join(save_path, config.config_name + r"_test_3b"))
            shape = engine.union([shape, sensor])

            if config.show_caps:
                shape = engine.add([shape, ball])

        if (config.trackball_in_wall or ("TRACKBALL" in config.thumb_style)) and (
            side == config.ball_side or config.ball_side == "both"
        ):
            tbprecut, tb, tbcutout, sensor, ball = generate_trackball_in_cluster(
                cluster(side)
            )

            shape = engine.difference(shape, [tbprecut])
            if cluster(side).has_btus():
                shape = engine.difference(shape, [tbcutout])
                shape = engine.union([shape, tb])
            else:
                # engine.export_file(shape=shape, fname=path.join(save_path, config.config_name + r"_test_1"))
                shape = engine.union([shape, tb])
                # engine.export_file(shape=shape, fname=path.join(save_path, config.config_name + r"_test_2"))
                shape = engine.difference(shape, [tbcutout])
                # engine.export_file(shape=shape, fname=path.join(save_path, config.config_name + r"_test_3a"))
                # engine.export_file(shape=engine.add([shape, sensor]), fname=path.join(save_path, config.config_name + r"_test_3b"))
                shape = engine.union([shape, sensor])

            if config.show_caps:
                shape = engine.add([shape, ball])

        block = engine.box(350, 350, 40)
        block = engine.translate(block, (0, 0, -20))
        shape = engine.difference(shape, [block])

        if config.show_caps:
            shape = engine.add([shape, cluster(side).thumbcaps(side=side)])
            shape = engine.add([shape, caps()])

        if side == "left":
            shape = engine.mirror(shape, "YZ")

        return shape

    def wrist_rest(base, plate, side="right"):
        rest = engine.import_file(str(parts_path / f"dactyl_wrist_rest_v3_{side}"))
        rest = engine.rotate(rest, (0, 0, -60))
        rest = engine.translate(rest, (30, -150, 26))
        rest = engine.union([rest, engine.translate(base, (0, 0, 5)), plate])
        return rest

    # NEEDS TO BE SPECIAL FOR CADQUERY
    def baseplate(wedge_angle=None, side="right"):
        if config.ENGINE == "cadquery":
            import cadquery as cq

            # shape = mod_r
            shape = engine.union(
                [case_walls(side=side), *screw_insert_outers(side=side)]
            )
            # tool = engine.translate(screw_insert_screw_holes(side=side), [0, 0, -10])
            tool = screw_insert_all_shapes(
                config.screw_hole_diameter / 2.0,
                config.screw_hole_diameter / 2.0,
                350,
                side=side,
            )
            for item in tool:
                item = engine.translate(item, [0, 0, -10])
                shape = engine.difference(shape, [item])

            shape = engine.translate(shape, (0, 0, -0.0001))

            square = cq.Workplane("XY").rect(1000, 1000)
            for wire in square.wires().objects:
                plane = cq.Workplane("XY").add(cq.Face.makeFromWires(wire))
            shape = engine.intersect(shape, plane)

            outside = shape.vertices(
                cq.DirectionMinMaxSelector(cq.Vector(1, 0, 0), True)
            ).objects[0]
            sizes = []
            max_val = 0
            inner_index = 0
            base_wires = shape.wires().objects
            for i_wire, wire in enumerate(base_wires):
                is_outside = False
                for vert in wire.Vertices():
                    if vert.toTuple() == outside.toTuple():
                        outer_wire = wire
                        outer_index = i_wire
                        is_outside = True
                        sizes.append(0)
                if not is_outside:
                    sizes.append(len(wire.Vertices()))
                if sizes[-1] > max_val:
                    inner_index = i_wire
                    max_val = sizes[-1]
            debugprint(sizes)
            inner_wire = base_wires[inner_index]

            # inner_plate = cq.Workplane('XY').add(cq.Face.makeFromWires(inner_wire))
            if wedge_angle is not None:
                # TODO: Implement wedge_angle functionality
                # This code path is incomplete - outerWire, innerWires, angleDegrees, axisStart, axisEnd are not defined
                # For now, use the same path as wedge_angle is None
                pass
            else:  # Changed from 'else' to allow code to run when wedge_angle is not None too
                inner_shape = cq.Workplane("XY").add(
                    cq.Solid.extrudeLinear(
                        inner_wire,
                        [],
                        cq.Vector(0, 0, config.base_thickness),
                    )
                )
                inner_shape = engine.translate(
                    inner_shape, (0, 0, -config.base_rim_thickness)
                )

                holes = []
                for i in range(len(base_wires)):
                    if i not in [inner_index, outer_index]:
                        holes.append(base_wires[i])
                cutout = [*holes, inner_wire]

                shape = cq.Workplane("XY").add(
                    cq.Solid.extrudeLinear(
                        outer_wire, cutout, cq.Vector(0, 0, config.base_rim_thickness)
                    )
                )
                hole_shapes = []
                for hole in holes:
                    loc = hole.Center()
                    hole_shapes.append(
                        engine.translate(
                            engine.cylinder(
                                config.screw_cbore_diameter / 2.0,
                                config.screw_cbore_depth,
                            ),
                            (loc.x, loc.y, 0),
                            # (loc.x, loc.y, config.screw_cbore_depth/2)
                        )
                    )
                shape = engine.difference(shape, hole_shapes)
                if config.pcb_screw_insert:
                    # adding pcb screw inserts
                    pcb_screw_shape = engine.translate(
                        pcb_screw_insert(side=side),
                        (0, 0, config.base_thickness),
                    )
                    shape = engine.union([shape, pcb_screw_shape])
                shape = engine.translate(shape, (0, 0, -config.base_rim_thickness))
                shape = engine.union([shape, inner_shape])

            return shape
        else:
            shape = engine.union(
                [case_walls(side=side), *screw_insert_outers(side=side)]
            )

            tool = engine.translate(
                engine.union(screw_insert_screw_holes(side=side)), [0, 0, -10]
            )
            base = engine.box(1000, 1000, 0.01)
            shape = shape - tool
            pcb_screw_shape = config.pcb_screw_insert(side=side)
            shape = engine.union([shape, pcb_screw_shape])

            shape = engine.intersect(shape, base)

            shape = engine.translate(shape, [0, 0, -0.001])

            return engine.projection(cut=True)(shape)

    def run():
        mod_r = model_side(side="right")
        engine.export_file(
            shape=mod_r, fname=str(save_path / (config.config_name + r"_right"))
        )

        base = baseplate(side="right")
        engine.export_file(
            shape=base, fname=str(save_path / (config.config_name + r"_right_plate"))
        )
        engine.export_dxf(
            shape=base, fname=str(save_path / (config.config_name + r"_right_plate"))
        )

        rest_r = wrist_rest(mod_r, base, side="right")
        engine.export_file(
            shape=rest_r,
            fname=str(save_path / (config.config_name + r"_right_wrist_rest")),
        )

        if symmetry == "asymmetric":
            mod_l = model_side(side="left")
            engine.export_file(
                shape=mod_l, fname=str(save_path / (config.config_name + r"_left"))
            )

            base_l = engine.mirror(baseplate(side="left"), "YZ")
            engine.export_file(
                shape=base_l,
                fname=str(save_path / (config.config_name + r"_left_plate")),
            )
            engine.export_dxf(
                shape=base_l,
                fname=str(save_path / (config.config_name + r"_left_plate")),
            )

            # rest_l = wrist_rest(mod_l, base_l, side="left")
            # engine.export_file(shape=rest_l, fname=save_path / (config.config_name + r"_left_wrist_rest"))

        else:
            engine.export_file(
                shape=engine.mirror(mod_r, "YZ"),
                fname=str(save_path / (config.config_name + r"_left")),
            )

            lbase = engine.mirror(base, "YZ")
            engine.export_file(
                shape=lbase,
                fname=str(save_path / (config.config_name + r"_left_plate")),
            )
            engine.export_dxf(
                shape=lbase,
                fname=str(save_path / (config.config_name + r"_left_plate")),
            )

        if config.ENGINE == "cadquery":
            import freecad_that as freecad

            freecad.generate_freecad_script(
                path.abspath(save_path),
                [
                    config.config_name + r"_right",
                    config.config_name + r"_left",
                    config.config_name + r"_right_plate",
                    config.config_name + r"_left_plate",
                ],
                config.config_name,
            )

        if config.oled_mount_type == "UNDERCUT":
            engine.export_file(
                shape=oled_undercut_mount_frame()[1],
                fname=save_path / (config.config_name + r"_oled_undercut_test"),
            )

        if config.oled_mount_type == "SLIDING":
            engine.export_file(
                shape=oled_sliding_mount_frame()[1],
                fname=save_path / (config.config_name + r"_oled_sliding_test"),
            )

        if config.oled_mount_type == "CLIP":
            oled_mount_location_xyz = (0.0, 0.0, -config.oled_mount_depth / 2)
            oled_mount_rotation_xyz = (0.0, 0.0, 0.0)
            engine.export_file(
                shape=oled_clip(),
                fname=save_path / (config.config_name + r"_oled_clip"),
            )
            engine.export_file(
                shape=oled_clip_mount_frame()[1],
                fname=save_path / (config.config_name + r"_oled_clip_test"),
            )
            engine.export_file(
                shape=engine.union((oled_clip_mount_frame()[1], oled_clip())),
                fname=save_path / (config.config_name + r"_oled_clip_assy_test"),
            )

    all_merged = locals().copy()
    for item in globals():
        all_merged[item] = globals()[item]

    def get_cluster(style):
        if style == CarbonfetCluster.name():
            clust = CarbonfetCluster(all_merged)
        elif style == MiniCluster.name():
            clust = MiniCluster(all_merged)
        elif style == MinidoxCluster.name():
            clust = MinidoxCluster(all_merged)
        elif style == TrackballOrbyl.name():
            clust = TrackballOrbyl(all_merged)
        elif style == TrackballWild.name():
            clust = TrackballWild(all_merged)
        elif style == TrackballBTU.name():
            clust = TrackballBTU(all_merged)
        elif style == TrackballCJ.name():
            clust = TrackballCJ(all_merged)
        elif style == CustomCluster.name():
            clust = CustomCluster(all_merged)
        else:
            clust = DefaultCluster(all_merged)

        return clust

    right_cluster = get_cluster(config.thumb_style)

    if right_cluster.is_tb:
        if config.ball_side == "both":
            left_cluster = right_cluster
        elif config.ball_side == "left":
            left_cluster = right_cluster
            right_cluster = get_cluster(config.other_thumb)
        else:
            left_cluster = get_cluster(config.other_thumb)
    elif config.other_thumb != "DEFAULT" and config.other_thumb != config.thumb_style:
        left_cluster = get_cluster(config.other_thumb)
    else:
        left_cluster = right_cluster  # this assumes config.thumb_style always config.overrides DEFAULT config.other_thumb

    run()


#
if __name__ == "__main__":
    make_dactyl()

    # base = baseplate()
    # engine.export_file(shape=base, fname=path.join(save_path, config.config_name + r"_plate"))
