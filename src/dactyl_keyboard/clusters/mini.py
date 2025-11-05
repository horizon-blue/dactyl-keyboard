from clusters.default_cluster import DefaultCluster
import json
import os


class MiniCluster(DefaultCluster):

    @staticmethod
    def name():
        return "MINI"

    def get_config(self):
        with open(os.path.join(".", "clusters", "json", "MINI.json"), mode='r') as fid:
            data = json.load(fid)

        superdata = super().get_config()

        # overwrite any super variables with this class' needs
        for item in data:
            superdata[item] = data[item]

        for item in superdata:
            if not hasattr(self, str(item)):
                print(self.name() + ": NO MEMBER VARIABLE FOR " + str(item))
                continue
            setattr(self, str(item), superdata[item])

        return superdata

    def __init__(self, parent_locals):
        self.num_keys = 5
        super().__init__(parent_locals)
        # have to repeat this for all classes/namespaces
        for item in parent_locals:
            globals()[item] = parent_locals[item]

    def thumborigin(self):
        # self.engine.debugprint('thumborigin()')
        origin = super().thumborigin()
        origin[2] = origin[2] - 4
        return origin

    def tl_place(self, shape):
        shape = self.engine.rotate(shape, [10, -23, 25])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-35, -16, -2])
        return shape

    def tr_place(self, shape):
        shape = self.engine.rotate(shape, [14, -15, 10])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-15, -10, 5])
        return shape

    def mr_place(self, shape):
        shape = self.engine.rotate(shape, [10, -23, 25])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-23, -34, -6])
        return shape

    def br_place(self, shape):
        shape = self.engine.rotate(shape, [6, -34, 35])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-39, -43, -16])
        return shape

    def bl_place(self, shape):
        shape = self.engine.rotate(shape, [6, -32, 35])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-51, -25, -11.5])
        return shape

    def fl_place(self, shape):
        shape = self.engine.rotate(shape, [0, -32, 40])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-25, -45, -15.5])
        return shape

    def thumb_1x_layout(self, shape, cap=False):
        self.engine.debugprint('thumb_1x_layout()')
        return self.engine.union([
            self.mr_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_mr_rotation])),
            self.br_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_br_rotation])),
            self.tl_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_tl_rotation])),
            self.bl_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_bl_rotation])),
        ])


    def thumb_15x_layout(self, shape, cap=False, plate=True):
        self.engine.debugprint('thumb_15x_layout()')
        return self.engine.union([self.tr_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_tr_rotation]))])

    def thumbcaps(self, side='right'):
        t1 = self.thumb_1x_layout(sa_cap(1))
        t15 = self.thumb_15x_layout(self.engine.rotate(sa_cap(1), [0, 0, rad2deg(pi / 2)]))
        return t1.add(t15)

    def thumb(self, side="right"):
        print('thumb()')
        shape = self.thumb_1x_layout(single_plate(side=side))
        shape = self.engine.union([shape, self.thumb_15x_layout(single_plate(side=side))])

        return shape

    def thumb_post_tr(self):
        self.engine.debugprint('thumb_post_tr()')
        return self.engine.translate(web_post(),
                         [(self.global_config.mount_width / 2) - self.global_config.post_adj, (self.global_config.mount_height / 2) - self.global_config.post_adj, 0]
                    )

    def thumb_post_tl(self):
        self.engine.debugprint('thumb_post_tl()')
        return self.engine.translate(web_post(),
                         [-(self.global_config.mount_width / 2) + self.global_config.post_adj, (self.global_config.mount_height / 2) - self.global_config.post_adj, 0]
                    )

    def thumb_post_bl(self):
        self.engine.debugprint('thumb_post_bl()')
        return self.engine.translate(web_post(),
                         [-(self.global_config.mount_width / 2) + self.global_config.post_adj, -(self.global_config.mount_height / 2) + self.global_config.post_adj, 0]
                    )

    def thumb_post_br(self):
        self.engine.debugprint('thumb_post_br()')
        return self.engine.translate(web_post(),
                         [(self.global_config.mount_width / 2) - self.global_config.post_adj, -(self.global_config.mount_height / 2) + self.global_config.post_adj, 0]
                    )

    def thumb_connectors(self, side="right"):
        print('thumb_connectors()')
        hulls = []

        # Top two
        hulls.append(
            self.engine.triangle_hulls(
                [
                    self.tl_place(web_post_tr()),
                    self.tl_place(web_post_br()),
                    self.tr_place(self.thumb_post_tl()),
                    self.tr_place(self.thumb_post_bl()),
                ]
            )
        )

        # bottom two on the right
        hulls.append(
            self.engine.triangle_hulls(
                [
                    self.br_place(web_post_tr()),
                    self.br_place(web_post_br()),
                    self.mr_place(web_post_tl()),
                    self.mr_place(web_post_bl()),
                ]
            )
        )

        # bottom two on the left
        hulls.append(
            self.engine.triangle_hulls(
                [
                    self.mr_place(web_post_tr()),
                    self.mr_place(web_post_br()),
                    self.tr_place(self.thumb_post_br()),
                ]
            )
        )

        # between top and bottom row
        hulls.append(
            self.engine.triangle_hulls(
                [
                    self.br_place(web_post_tl()),
                    self.bl_place(web_post_bl()),
                    self.br_place(web_post_tr()),
                    self.bl_place(web_post_br()),
                    self.mr_place(web_post_tl()),
                    self.tl_place(web_post_bl()),
                    self.mr_place(web_post_tr()),
                    self.tl_place(web_post_br()),
                    self.tr_place(web_post_bl()),
                    self.mr_place(web_post_tr()),
                    self.tr_place(web_post_br()),
                ]
            )
        )
        # top two to the main keyboard, starting on the left
        hulls.append(
            self.engine.triangle_hulls(
                [
                    self.tl_place(web_post_tl()),
                    self.bl_place(web_post_tr()),
                    self.tl_place(web_post_bl()),
                    self.bl_place(web_post_br()),
                    self.mr_place(web_post_tr()),
                    self.tl_place(web_post_bl()),
                    self.tl_place(web_post_br()),
                    self.mr_place(web_post_tr()),
                ]
            )
        )
        # top two to the main keyboard, starting on the left
        hulls.append(
            self.engine.triangle_hulls(
                [
                    self.tl_place(web_post_tl()),
                    key_place(web_post_bl(), 0, self.global_config.cornerrow),
                    self.tl_place(web_post_tr()),
                    key_place(web_post_br(), 0, self.global_config.cornerrow),
                    self.tr_place(self.thumb_post_tl()),
                    key_place(web_post_bl(), 1, self.global_config.cornerrow),
                    self.tr_place(self.thumb_post_tr()),
                    key_place(web_post_br(), 1, self.global_config.cornerrow),
                    key_place(web_post_tl(), 2, lastrow),
                    key_place(web_post_bl(), 2, lastrow),
                    self.tr_place(self.thumb_post_tr()),
                    key_place(web_post_bl(), 2, lastrow),
                    self.tr_place(self.thumb_post_br()),
                    key_place(web_post_br(), 2, lastrow),
                    key_place(web_post_bl(), 3, lastrow),
                    key_place(web_post_tr(), 2, lastrow),
                    key_place(web_post_tl(), 3, lastrow),
                    key_place(web_post_bl(), 3, self.global_config.cornerrow),
                    key_place(web_post_tr(), 3, lastrow),
                    key_place(web_post_br(), 3, self.global_config.cornerrow),
                ]
            )
        )
        hulls.append(
            self.engine.triangle_hulls(
                [
                    key_place(web_post_tr(), 3, lastrow),
                    key_place(web_post_br(), 3, lastrow),
                    key_place(web_post_bl(), 4, self.global_config.cornerrow),
                ]
            )
        )

        hulls.append(
            self.engine.triangle_hulls(
                [
                    key_place(web_post_tr(), 3, lastrow),
                    key_place(web_post_br(), 3, self.global_config.cornerrow),
                    key_place(web_post_bl(), 4, self.global_config.cornerrow),
                ]
            )
        )
        hulls.append(
            self.engine.triangle_hulls(
                [
                    key_place(web_post_br(), 1, self.global_config.cornerrow),
                    key_place(web_post_tl(), 2, lastrow),
                    key_place(web_post_bl(), 2, self.global_config.cornerrow),
                    key_place(web_post_tr(), 2, lastrow),
                    key_place(web_post_br(), 2, self.global_config.cornerrow),
                    key_place(web_post_bl(), 3, self.global_config.cornerrow),
                ]
            )
        )

        return self.engine.union(hulls)

    def walls(self, side="right"):
        print('thumb_walls()')
        # thumb, walls
        shape = self.engine.union([wall_brace(self.mr_place, 0, -1, web_post_br(), self.tr_place, 0, -1, self.thumb_post_br())])
        shape = self.engine.union([shape, wall_brace(self.mr_place, 0, -1, web_post_br(), self.mr_place, 0, -1, web_post_bl())])
        shape = self.engine.union([shape, wall_brace(self.br_place, 0, -1, web_post_br(), self.br_place, 0, -1, web_post_bl())])
        shape = self.engine.union([shape, wall_brace(self.bl_place, 0, 1, web_post_tr(), self.bl_place, 0, 1, web_post_tl())])
        shape = self.engine.union([shape, wall_brace(self.br_place, -1, 0, web_post_tl(), self.br_place, -1, 0, web_post_bl())])
        shape = self.engine.union([shape, wall_brace(self.bl_place, -1, 0, web_post_tl(), self.bl_place, -1, 0, web_post_bl())])
        # thumb, corners
        shape = self.engine.union([shape, wall_brace(self.br_place, -1, 0, web_post_bl(), self.br_place, 0, -1, web_post_bl())])
        shape = self.engine.union([shape, wall_brace(self.bl_place, -1, 0, web_post_tl(), self.bl_place, 0, 1, web_post_tl())])
        # thumb, tweeners
        shape = self.engine.union([shape, wall_brace(self.mr_place, 0, -1, web_post_bl(), self.br_place, 0, -1, web_post_br())])
        shape = self.engine.union([shape, wall_brace(self.bl_place, -1, 0, web_post_bl(), self.br_place, -1, 0, web_post_tl())])
        shape = self.engine.union([shape, wall_brace(self.tr_place, 0, -1, self.thumb_post_br(), (lambda sh: key_place(sh, 3, lastrow)), 0, -1, web_post_bl())])

        return shape


    def connection(self, side='right'):
        print('thumb_connection()')
        # clunky bit on the top left thumb connection  (normal connectors don't work well)
        # clunky bit on the top left thumb connection  (normal connectors don't work well)
        shape = self.engine.union([self.engine.bottom_hull(
            [
                left_key_place(self.engine.translate(web_post(), wall_locate2(-1, 0)), self.global_config.cornerrow, -1, low_corner=True, side=side),
                left_key_place(self.engine.translate(web_post(), wall_locate3(-1, 0)), self.global_config.cornerrow, -1, low_corner=True, side=side),
                self.bl_place(self.engine.translate(web_post_tr(), wall_locate2(-0.3, 1))),
                self.bl_place(self.engine.translate(web_post_tr(), wall_locate3(-0.3, 1))),
            ]
        )])

        shape = self.engine.union([shape,
                       self.engine.hull_from_shapes(
                           [
                               left_key_place(self.engine.translate(web_post(), wall_locate2(-1, 0)), self.global_config.cornerrow, -1, low_corner=True, side=side),
                               left_key_place(self.engine.translate(web_post(), wall_locate3(-1, 0)), self.global_config.cornerrow, -1, low_corner=True, side=side),
                               self.bl_place(self.engine.translate(web_post_tr(), wall_locate2(-0.3, 1))),
                               self.bl_place(self.engine.translate(web_post_tr(), wall_locate3(-0.3, 1))),
                               self.tl_place(web_post_tl()),
                           ]
                       )])

        shape = self.engine.union([shape,
                       self.engine.hull_from_shapes(
                           [
                               left_key_place(web_post(), self.global_config.cornerrow, -1, low_corner=True, side=side),
                               left_key_place(self.engine.translate(web_post(), wall_locate1(-1, 0)), self.global_config.cornerrow, -1, low_corner=True, side=side),
                               left_key_place(self.engine.translate(web_post(), wall_locate2(-1, 0)), self.global_config.cornerrow, -1, low_corner=True, side=side),
                               left_key_place(self.engine.translate(web_post(), wall_locate3(-1, 0)), self.global_config.cornerrow, -1, low_corner=True, side=side),
                               self.tl_place(web_post_tl()),
                           ]
                       )])

        shape = self.engine.union([shape,
                       self.engine.hull_from_shapes(
                           [
                               left_key_place(web_post(), self.global_config.cornerrow, -1, low_corner=True, side=side),
                               left_key_place(self.engine.translate(web_post(), wall_locate1(-1, 0)), self.global_config.cornerrow, -1, low_corner=True, side=side),
                               key_place(web_post_bl(), 0, self.global_config.cornerrow),
                               self.tl_place(web_post_tl()),
                           ]
                       )])

        shape = self.engine.union([shape,
                       self.engine.hull_from_shapes(
                           [
                               self.bl_place(web_post_tr()),
                               self.bl_place(self.engine.translate(web_post_tr(), wall_locate1(-0.3, 1))),
                               self.bl_place(self.engine.translate(web_post_tr(), wall_locate2(-0.3, 1))),
                               self.bl_place(self.engine.translate(web_post_tr(), wall_locate3(-0.3, 1))),
                               self.tl_place(web_post_tl()),
                           ]
                       )])

        return shape

    def screw_positions(self):
        position = self.thumborigin()
        position = list(np.array(position) + np.array([-29, -51, -16]))
        position[2] = 0

        return position
