$(document).ready(function () {
    // 运维负责人多选
    $("#ApplyOperator").multiSelect({
        selectableHeader: "<label><i class='fa fa-search'></i></label>" +
        "<input type='text' class='search-input' autocomplete='off' placeholder=' 搜索'>",
        selectableFooter: "<div id='select-all'><a href='#'>全选 <i class='fa fa-arrow-right'></i></a></div>",
        selectionFooter: "<div  id='deselect-all'><a href='#'><i class='fa fa-arrow-left'> 撤销</i></a></div>",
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
    $("#select-all").click(function () {
        $("#ApplyOperator").multiSelect('select_all');
        return false;
    });
    $("#deselect-all").click(function () {
        $("#ApplyOperator").multiSelect('deselect_all');
        return false;
    });

    // 开发负责人多选
    $("#ApplyDeveloper").multiSelect({
        selectableHeader: "<label><i class='fa fa-search'></i></label>" +
        "<input type='text' class='search-input' autocomplete='off' placeholder=' 搜索'>",
        selectableFooter: "<div id='select-all'><a href='#'>全选 <i class='fa fa-arrow-right'></i></a></div>",
        selectionFooter: "<div  id='deselect-all'><a href='#'><i class='fa fa-arrow-left'> 撤销</i></a></div>",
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
    $("#select-all").click(function () {
        $("#ApplyDeveloper").multiSelect('select_all');
        return false;
    });
    $("#deselect-all").click(function () {
        $("#ApplyDeveloper").multiSelect('deselect_all');
        return false;
    });

    // 灰度机器选择
    $("#ApplyPartHosts").multiSelect({
        selectableHeader: "<label><i class='fa fa-search'></i></label>" +
        "<input type='text' class='search-input' autocomplete='off' placeholder=' 搜索'>",
        selectableFooter: "<div id='select-all'><a href='#'>全选 <i class='fa fa-arrow-right'></i></a></div>",
        selectionFooter: "<div  id='deselect-all'><a href='#'><i class='fa fa-arrow-left'> 撤销</i></a></div>",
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
    $("#select-all").click(function () {
        $("#ApplyPartHosts").multiSelect('select_all');
        return false;
    });
    $("#deselect-all").click(function () {
        $("#ApplyPartHosts").multiSelect('deselect_all');
        return false;
    });
});