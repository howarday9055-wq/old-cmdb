function multi_select(selector_flag) {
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

$(document).ready(function () {
    // 运维负责人多选
    multi_select("ApplyOperator");

    // 开发负责人多选
    multi_select("ApplyDeveloper");

    // 灰度机器选择
    multi_select("ApplyPartHosts")
});