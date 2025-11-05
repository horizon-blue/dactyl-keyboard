from clusters.default_cluster import DefaultCluster
import json
import os

class CustomCluster(DefaultCluster):

    @staticmethod
    def name():
        return "CUSTOM"

    def get_config(self):
        with open(os.path.join(".", "clusters", "json", "CUSTOM.json"), mode='r') as fid:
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
        self.num_keys = 7
        super().__init__(parent_locals)
        # have to repeat this for all classes/namespaces
        for item in parent_locals:
            globals()[item] = parent_locals[item]

    def tl_place(self, shape):
        self.engine.debugprint('tl_place()')
        shape = self.engine.rotate(shape, [9.5, -12, 10])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-32.5, -17.5, -2.5])
        return shape

    def tr_place(self, shape):
        self.engine.debugprint('tr_place()')
        shape = self.engine.rotate(shape, [10, -9, 10])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-12, -16, 1])
        return shape

    def mr_place(self, shape):
        self.engine.debugprint('mr_place()')
        shape = self.engine.rotate(shape, [-6, -28, 48])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-29, -40, -9])
        return shape

    def ml_place(self, shape):
        self.engine.debugprint('ml_place()')
        shape = self.engine.rotate(shape, [6, -28, 45])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-49, -27, -8])
        return shape

    def br_place(self, shape):
        self.engine.debugprint('br_place()')
        shape = self.engine.rotate(shape, [-16, -27, 54])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-37.8, -55.3, -19.3])
        return shape

    def bl_place(self, shape):
        self.engine.debugprint('bl_place()')
        shape = self.engine.rotate(shape, [-4, -29, 52])
        shape = self.engine.translate(shape, self.thumborigin())
        shape = self.engine.translate(shape, [-56.3, -43.3, -18.5])
        return shape

    def thumb_1x_layout(self, shape, cap=False):
        self.engine.debugprint('thumb_1x_layout()')
        if cap:
            shape_list = [
                self.mr_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_mr_rotation])),
                self.ml_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_ml_rotation])),
                self.br_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_br_rotation])),
                self.bl_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_bl_rotation])),
                self.tr_place(self.engine.rotate(self.engine.rotate(shape, (0, 0, 90)), [0, 0, self.thumb_plate_tr_rotation])),
                self.tl_place(self.engine.rotate(self.engine.rotate(shape, (0, 0, 90)), [0, 0, self.thumb_plate_tl_rotation]))
            ]

            # if self.global_config.default_1U_cluster:
            #     # shape_list.append(self.tr_place(self.engine.rotate(self.engine.rotate(shape, (0, 0, 90)), [0, 0, self.thumb_plate_tr_rotation])))
            #     shape_list.append(self.tr_place(self.engine.rotate(self.engine.rotate(shape, (0, 0, 90)), [0, 0, self.thumb_plate_tr_rotation])))
            #     shape_list.append(self.tl_place(self.engine.rotate(self.engine.rotate(shape, (0, 0, 90)), [0, 0, self.thumb_plate_tl_rotation])))
            shapes = self.engine.add(shape_list)

        else:
            shape_list = [
                self.mr_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_mr_rotation])),
                self.ml_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_ml_rotation])),
                self.br_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_br_rotation])),
                self.bl_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_bl_rotation])),
                self.tr_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_tr_rotation])),
                self.tl_place(self.engine.rotate(shape, [0, 0, self.thumb_plate_tl_rotation]))
            ]

            shapes = self.engine.union(shape_list)
        return shapes

    def thumbcaps(self, side='right'):
        t1 = self.thumb_1x_layout(sa_cap(1), cap=True)
        if not self.global_config.default_1U_cluster:
            t1.add(self.thumb_15x_layout(sa_cap(1), cap=True))
        return t1

    def thumb(self, side="right"):
        print('thumb()')
        shape = self.thumb_1x_layout(self.engine.rotate(single_plate(side=side), (0, 0, -90)))

        return shape

    def thumb_post_tr(self):
        self.engine.debugprint('thumb_post_tr()')
        return self.engine.translate(web_post(),
                         [(self.global_config.mount_width / 2) - self.global_config.post_adj, ((self.global_config.mount_height / 2)) - self.global_config.post_adj, 0]
                         )

    def thumb_post_tl(self):
        self.engine.debugprint('thumb_post_tl()')
        return self.engine.translate(web_post(),
                         [-(self.global_config.mount_width / 2) + self.global_config.post_adj, ((self.global_config.mount_height / 2)) - self.global_config.post_adj, 0]
                         )

    def thumb_post_bl(self):
        self.engine.debugprint('thumb_post_bl()')
        return self.engine.translate(web_post(),
                         [-(self.global_config.mount_width / 2) + self.global_config.post_adj, -((self.global_config.mount_height / 2)) + self.global_config.post_adj, 0]
                         )

    def thumb_post_br(self):
        self.engine.debugprint('thumb_post_br()')
        return self.engine.translate(web_post(),
                         [(self.global_config.mount_width / 2) - self.global_config.post_adj, -((self.global_config.mount_height / 2)) + self.global_config.post_adj, 0]
                         )
