from constants import *
from time import localtime, sleep
from work_with_a_PC import manage_nftables_cli, get_active_hosts


def  time_between(time_limits = list[list[int]], time = list[int]) -> bool:
    time_limits, time = [time_limits[0][::-1], time_limits[1][::-1]], time[::-1]

    nach_time = 0
    for i in range(3):
        nach_time += time_limits[0][i] * 60 ** i

    kon_time = 0
    for i in range(3):
        kon_time += time_limits[1][i] * 60 ** i

    escom_time = 0
    for i in range(3):
        escom_time += time[i] * 60 ** i

    return nach_time <= escom_time <= kon_time


def main():
    flag_internet = False

    while True:
        sleep(60)
        loc_time = localtime()
        loc_weekday = loc_time.tm_wday
        loc_time = [int(loc_time.tm_hour), int(loc_time.tm_min), int(loc_time.tm_sec)]

        now_lesson = 0
        for i, lesson in enumerate(Lesson_time):
            if time_between(lesson, loc_time):
                now_lesson = i + 1

        if now_lesson:
            now_lesson = Lesson_schedule[loc_weekday][now_lesson - 1]
            if now_lesson in Good_class:
                hosts = get_active_hosts()
                for ip in hosts:
                    manage_nftables_cli(ip, Password_root)
                flag_internet = True

        if flag_internet and not now_lesson:
            hosts = get_active_hosts()
            for ip in hosts:
                manage_nftables_cli(ip, Password_root, action=False)
            flag_internet = False



if __name__ == '__main__':
    main()