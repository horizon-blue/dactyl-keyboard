"""
Configuration module for Dactyl Manuform keyboard generator.

This module provides a proper dataclass-based configuration system
to replace the previous globals() pattern.
"""

import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from dataclasses_json import dataclass_json


@dataclass_json
@dataclass
class OLEDConfiguration:
    """Configuration for a specific OLED mount type."""

    oled_mount_width: float
    oled_mount_height: float
    oled_mount_rim: float
    oled_mount_depth: float
    oled_mount_cut_depth: float
    oled_mount_location_xyz: List[float]
    oled_mount_rotation_xyz: List[float]
    oled_left_wall_x_offset_override: float
    oled_left_wall_z_offset_override: float
    oled_left_wall_lower_y_offset: float
    oled_left_wall_lower_z_offset: float

    # Optional fields that may not be present in all configurations
    oled_mount_undercut: Optional[float] = None
    oled_mount_undercut_thickness: Optional[float] = None
    oled_thickness: Optional[float] = None
    oled_edge_overlap_end: Optional[float] = None
    oled_edge_overlap_connector: Optional[float] = None
    oled_edge_overlap_thickness: Optional[float] = None
    oled_edge_overlap_clearance: Optional[float] = None
    oled_edge_chamfer: Optional[float] = None
    oled_mount_bezel_thickness: Optional[float] = None
    oled_mount_bezel_chamfer: Optional[float] = None
    oled_mount_connector_hole: Optional[float] = None
    oled_screen_start_from_conn_end: Optional[float] = None
    oled_screen_length: Optional[float] = None
    oled_screen_width: Optional[float] = None
    oled_clip_thickness: Optional[float] = None
    oled_clip_width: Optional[float] = None
    oled_clip_overhang: Optional[float] = None
    oled_clip_extension: Optional[float] = None
    oled_clip_width_clearance: Optional[float] = None
    oled_clip_undercut: Optional[float] = None
    oled_clip_undercut_thickness: Optional[float] = None
    oled_clip_y_gap: Optional[float] = None
    oled_clip_z_gap: Optional[float] = None


@dataclass_json
@dataclass
class DactylConfig:
    """Configuration for the Dactyl Manuform keyboard generator."""

    # Engine and file settings
    ENGINE: str = "solid"  # 'solid' or 'cadquery'
    save_dir: str = "."
    overrides: str = ""
    save_name: Optional[str] = None
    config_name: str = "DM"

    # Display settings
    show_caps: bool = False
    show_pcbs: bool = False

    # Keyboard dimensions
    nrows: int = 5
    ncols: int = 6

    # Curvature parameters
    alpha: float = 0.26179916666666664  # row curvature
    beta: float = 0.08726638888888888  # column curvature
    centercol: int = 3
    centerrow_offset: int = 3
    tenting_angle: float = 0.24479916666666664

    # Layout settings
    symmetry: str = "symmetric"  # "symmetric" or "asymmetric"
    column_style_gt5: str = "orthographic"
    column_style: str = "standard"
    full_last_rows: bool = True
    keyboard_z_offset: float = 10

    # Thumb cluster settings
    thumb_style: str = "DEFAULT"
    default_1U_cluster: bool = True

    # Trackball in wall settings
    trackball_in_wall: bool = False
    tbiw_ball_center_row: float = 0.2
    tbiw_translational_offset: List[float] = field(
        default_factory=lambda: [0.0, 0.0, 0.0]
    )
    tbiw_rotation_offset: List[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])
    tbiw_left_wall_x_offset_override: float = 50.0
    tbiw_left_wall_z_offset_override: float = 0.0
    tbiw_left_wall_lower_y_offset: float = 0.0
    tbiw_left_wall_lower_z_offset: float = 0.0
    tbiw_oled_center_row: float = 0.75
    tbiw_oled_translation_offset: List[float] = field(
        default_factory=lambda: [-3.5, 0, 1.5]
    )
    tbiw_oled_rotation_offset: List[float] = field(default_factory=lambda: [0, 0, 0])

    # Trackball thumb cluster settings
    other_thumb: str = "DEFAULT"
    ball_side: str = "right"
    trackball_modular: bool = False
    trackball_Usize: float = 1.5
    ball_diameter: float = 34.0
    ball_wall_thickness: float = 3
    ball_gap: float = 1.0
    trackball_hole_diameter: float = 36.5
    trackball_hole_height: float = 40
    trackball_plate_thickness: float = 3
    trackball_plate_width: float = 2
    tb_socket_translation_offset: List[float] = field(
        default_factory=lambda: [0, 0, 2.0]
    )
    tb_socket_rotation_offset: List[float] = field(default_factory=lambda: [0, 0, 0])
    tb_btu_socket_translation_offset: List[float] = field(
        default_factory=lambda: [0, 0, -22.0]
    )
    tb_btu_socket_rotation_offset: List[float] = field(
        default_factory=lambda: [0, 0, 40]
    )
    tb_sensor_translation_offset: List[float] = field(default_factory=lambda: [0, 0, 0])
    tb_sensor_rotation_offset: List[float] = field(default_factory=lambda: [0, 0, 0])

    # Pinky column settings
    pinky_1_5U: bool = False
    first_1_5U_row: int = 0
    last_1_5U_row: int = 3

    # Size adjustments
    extra_width: float = 2.5
    extra_height: float = 1.0
    extra_width_15u: float = 5.95

    # Wall settings
    wall_z_offset: float = 15
    wall_x_offset: float = 5
    wall_y_offset: float = 6
    left_wall_x_offset: float = 8
    left_wall_z_offset: float = 3
    left_wall_lower_y_offset: float = 0
    left_wall_lower_z_offset: float = 0
    wall_thickness: float = 4.5
    wall_base_y_thickness: float = 4.5
    wall_base_x_thickness: float = 4.5
    wall_base_back_thickness: float = 4.5

    # Fixed column settings
    fixed_angles: List[float] = field(default_factory=list)
    fixed_x: List[float] = field(default_factory=list)
    fixed_z: List[float] = field(default_factory=list)
    fixed_tenting: float = 0.0

    # Plate settings
    plate_style: str = "NOTCH"  # "NUB", "HS_NUB", "UNDERCUT", "HS_UNDERCUT", "NOTCH", "HS_NOTCH", "HOLE", "HS_HOLE"
    hole_keyswitch_height: float = 14.0
    hole_keyswitch_width: float = 14.0
    nub_keyswitch_height: float = 14.4
    nub_keyswitch_width: float = 14.4
    undercut_keyswitch_height: float = 14.0
    undercut_keyswitch_width: float = 14.0
    notch_width: float = 5.0
    sa_profile_key_height: float = 12.7
    sa_length: float = 18.5
    sa_double_length: float = 37.5
    plate_thickness: float = 4.6
    plate_rim: float = 2.0
    clip_thickness: float = 1.4
    clip_undercut: float = 1.0
    undercut_transition: float = 0.2
    plate_file_name: Optional[str] = None
    plate_offset: float = -6

    # OLED settings
    oled_mount_type: Optional[str] = None
    oled_center_row: float = 1.25
    oled_translation_offset: List[float] = field(default_factory=lambda: [0, 0, 4])
    oled_rotation_offset: List[float] = field(default_factory=lambda: [0, 0, 0])
    oled_configurations: Dict[str, OLEDConfiguration] = field(default_factory=dict)

    # Web and post settings
    web_thickness: float = 4.0
    post_size: float = 0.1
    post_adj: float = 0
    screws_offset: str = "INSIDE"  # "INSIDE", "OUTSIDE", "ORIGINAL"
    screw_insert_height: float = 3.8
    screw_insert_bottom_radius: float = 2.255
    screw_insert_top_radius: float = 2.0
    wire_post_height: float = 7
    wire_post_overhang: float = 3.5
    wire_post_diameter: float = 2.6

    # Controller mount settings
    controller_mount_type: str = "EXTERNAL"
    external_holder_height: float = 12.5
    external_holder_width: float = 28.75
    external_holder_xoffset: float = -5.0
    external_holder_yoffset: float = -4.5
    screw_hole_diameter: float = 3.0
    pcb_size: float = 50.0
    pcb_screw_insert: bool = True
    pcb_screw_insert_height: float = 2.0
    pcb_screw_insert_diameter: float = 3.0

    # Base settings
    base_thickness: float = 3.0
    base_offset: float = 3.0
    base_rim_thickness: float = 5.0
    screw_cbore_diameter: float = 6.0
    screw_cbore_depth: float = 2.5

    # Plate holes settings
    plate_holes: bool = False
    plate_holes_xy_offset: List[float] = field(default_factory=lambda: [0.0, 0.0])
    plate_holes_width: float = 14.3
    plate_holes_height: float = 14.3
    plate_holes_diameter: float = 1.7
    plate_holes_depth: float = 20.0

    # PCB settings
    pcb_width: float = 18.0
    pcb_height: float = 18.0
    pcb_thickness: float = 1.5
    pcb_hole_diameter: float = 2
    pcb_hole_pattern_width: float = 14.3
    pcb_hole_pattern_height: float = 14.3

    # Column offsets (list of [x, y, z] offsets for each column)
    column_offsets: List[List[float]] = field(default_factory=list)

    def apply_oled_configuration(self, mount_type: str) -> None:
        """Apply OLED configuration from oled_configurations dict."""
        if mount_type not in self.oled_configurations:
            return

        oled_config = self.oled_configurations[mount_type]
        # Apply all non-None attributes from the OLED configuration
        for key, value in oled_config.to_dict().items():
            if value is not None:
                setattr(self, key, value)


def load_config(config_path: str = "run_config.json") -> DactylConfig:
    """Load configuration from a JSON file."""

    with open(config_path, "r") as f:
        data = json.load(f)

    return DactylConfig.from_dict(data)
