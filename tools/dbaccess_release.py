import zipfile
import paramiko


def unzip_file(zip_file, target_dir):
    try:
        zip_file = zipfile.ZipFile(zip_file, mode='r')
        zip_file.extractall(target_dir)
        return {'RC': 0, 'RETURN': '解压成功'}
    except Exception as e:
        return {'RC': 1, 'RETURN': e}


def make_symbolic_link(host, src, dest):
    pass