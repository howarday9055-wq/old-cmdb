// import Multiselect from './vue-multiselect/src/index.js';
Vue.config.productionTip = false;

function multi_select(selector_flag) {
    // console.log("execute outer method multi_select");
    var selector = "#" + selector_flag;
    var ms_selector = "#ms-" + selector_flag;
    $(selector).multiSelect({
        selectableHeader: "<label><i class='fa fa-search'></i></label>" +
        "<input type='text' class='search-input' autocomplete='off' placeholder=' 过滤'>",
        selectableFooter: "<div class='select-all'><a href='#'>全选 <i class='fa fa-arrow-right'></i></a></div>",
        selectionFooter: "<div  class='deselect-all'><a href='#'><i class='fa fa-arrow-left'> 撤销</i></a></div>",
        selectableOptgroup: true,
        afterInit: function (ms) {
            var that = this,
                $selectableSearch = that.$selectableUl.prev(),
                selectableSearchString = '#' + that.$container.attr('id') + ' .ms-elem-selectable:not(.ms-selected)';
            that.qs1 = $selectableSearch.quicksearch(selectableSearchString).on('keydown', function (e) {
                if (e.which === 40) {
                    that.$selectableUl.focus();
                    return false;
                }
            });
        },
        afterSelect: function () {
            this.qs1.cache();
        },
        afterDeselect: function () {
            this.qs1.cache();
        }
    });
    $(ms_selector + ' .select-all').click(function () {
        $(selector).multiSelect('select_all');
        return false;
    });
    $(ms_selector + ' .deselect-all').click(function () {
        $(selector).multiSelect('deselect_all');
        return false;
    });
}

let app = new Vue({
    delimiters: ['${', '}'],
    el: '#db_switch_app',
    // components: {
    //     Multiselect
    // },
    data() {
        return {
            return_data: null,
            app_data: null,
            this_business: '',
            current_idc: '',
            loading: true,
            errored: false,
            checkedElements: [],
            errors: []
        }
    },
    mounted() {
        // this.$nextTick(function() {
        jQuery('input[type="checkbox"].flat-red').iCheck({
            checkboxClass: 'icheckbox_flat-green',
            radioClass: 'iradio_flat-green',
            increaseArea: '20%' // optional
        });
        // });
        jQuery('input[type="checkbox"].flat-red').on('ifChecked', function (e) {
            // console.log('Checked');
            let data = app.$data.checkedElements;
            let business = $(this).val();
            app.$data.this_business = business;
            data.push(business);
            if (data.length > 1) {
                layui.use('layer', function () {
                    var layer = layui.layer;
                    layer.alert("只能选择一项！", {icon: 2, title: "警告"}, function (index) {
                        jQuery('input[type="checkbox"]').iCheck('uncheck');
                        data = [];
                        layer.close(index);
                    })
                })
            } else {
                axios
                    .get(`/db_switch/api/hosts_info/?search=${business}`)
                    .then(response => {
                        app.$data.app_data = response.data.results;
                        app.current_idc = response.data.results[0].tag.current_idc.name;
                    })
                    .catch(error => {
                        console.log(error);
                    })
                    .finally(() => {
                        multi_select("inputOldMaster");
                        multi_select("inputOldSlave");
                        multi_select("inputNewMaster");
                        app.multi_select("inputNewSlave")
                    })
            }
        });
        jQuery('input[type="checkbox"].flat-red').on('ifUnchecked', function (e) {
            // console.log('Unchecked');
            let data = app.$data.checkedElements;
            data.splice(data.indexOf($(this).val()), 1)
        });
    },
    methods: {
        multi_select(selector_flag){
            // console.log("execute inside method multi_select");
            var selector = "#" + selector_flag;
            var ms_selector = "#ms-" + selector_flag;
            jQuery(selector).multiSelect({
                selectableHeader: "<label><i class='fa fa-search'></i></label>" +
                "<input type='text' class='search-input' autocomplete='off' placeholder=' 过滤'>",
                selectableFooter: "<div class='select-all'><a href='#'>全选 <i class='fa fa-arrow-right'></i></a></div>",
                selectionFooter: "<div  class='deselect-all'><a href='#'><i class='fa fa-arrow-left'> 撤销</i></a></div>",
                selectableOptgroup: true,
                afterInit: function (ms) {
                    var that = this,
                        $selectableSearch = that.$selectableUl.prev(),
                        selectableSearchString = '#' + that.$container.attr('id') + ' .ms-elem-selectable:not(.ms-selected)';
                    that.qs1 = $selectableSearch.quicksearch(selectableSearchString).on('keydown', function (e) {
                        if (e.which === 40) {
                            that.$selectableUl.focus();
                            return false;
                        }
                    });
                },
                afterSelect: function () {
                    this.qs1.cache();
                },
                afterDeselect: function () {
                    this.qs1.cache();
                }
            });
            jQuery(ms_selector + ' .select-all').click(function () {
                $(selector).multiSelect('select_all');
                return false;
            });
            jQuery(ms_selector + ' .deselect-all').click(function () {
                $(selector).multiSelect('deselect_all');
                return false;
            });
        },
        exec_switch_db(e){
            jQuery(".form-horizontal").validate({
                rules: {
                    old_master_hosts: "required",
                    old_slave_hosts: "required",
                    new_master_hosts: 'required',
                    new_slave_hosts: 'required'
                },
                messages: {
                    old_master_hosts: "必选项",
                    old_slave_hosts: "必选项",
                    new_master_hosts: "必选项",
                    new_slave_hosts: "必选项"
                },
                submitHandler: () => {
                    layui.use('layer', function(){
                        layer.confirm("确定以上操作？", {
                            icon: 3,
                            offset: '100px',
                            btn: ['取消', '确定']
                        }, function(index){
                            layer.close(index)
                        }, function(index){
                            let old_master_hosts = $('#inputOldMaster').val();
                            let old_slave_hosts = $('#inputOldSlave').val();
                            let new_master_hosts = $('#inputNewMaster').val();
                            let new_slave_hosts = $('#inputNewSlave').val();
                            layer.msg(`${old_master_hosts}\n${old_slave_hosts}\n${new_master_hosts}\n${new_slave_hosts}`, {
                                icon: 1
                            });
                            var load_index = layer.load(1);
                            axios
                                .post('/db_switch/switch_master_slave/', {
                                    business: app.$data.this_business,
                                    old_master_hosts: old_master_hosts,
                                    old_slave_hosts: old_slave_hosts,
                                    new_master_hosts: new_master_hosts,
                                    new_slave_hosts: new_slave_hosts
                                })
                                .then(response => {
                                    console.log(response.data)
                                })
                                .catch(error => {
                                    console.log(error)
                                })
                                .finally(() => {
                                    console.log('finish');
                                    layer.close(load_index);
                                })
                        })
                    })
                }
            });
        }
    }
});
