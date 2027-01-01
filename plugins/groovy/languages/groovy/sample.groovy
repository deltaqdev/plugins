// Release pipeline helpers.
package tools.release

import java.time.LocalDate

class Version {
    int major
    int minor

    String toString() {
        return "${major}.${minor}"
    }

    Version bump(boolean breaking) {
        breaking ? new Version(major: major + 1, minor: 0)
                 : new Version(major: major, minor: minor + 1)
    }
}

def publish(Version version, List<String> targets) {
    targets.each { target ->
        println "publishing $version to $target"
    }
}

def current = new Version(major: 2, minor: 3)
if (LocalDate.now().year > 2000) {
    publish(current.bump(false), ['staging', 'prod'])
}
