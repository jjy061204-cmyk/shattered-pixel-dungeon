/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.watabou.noosa;

import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;

public class Group extends Gizmo {

	protected ArrayList<Gizmo> members;
	
	// Accessing it is a little faster,
	// than calling members.getSize()
	public int length;
	
	public Group() {
		members = new ArrayList<>();
		length = 0;
	}
	
	@Override
	public synchronized void destroy() { com.watabou.noosa.LockProbe.group( this );
		super.destroy();
		for (int i=0; i < length; i++) {
			Gizmo g = members.get( i );
			if (g != null) {
				g.destroy();
			}
		}
		
		if (members != null) {
			members.clear();
			members = null;
		}
		length = 0;
	}
	
	@Override
	public synchronized void update() { com.watabou.noosa.LockProbe.group( this );
		for (int i=0; i < length; i++) {
			Gizmo g = members.get( i );
			if (g != null && g.exists && g.active) {
				g.update();
			}
		}
	}
	
	@Override
	public synchronized void draw() { com.watabou.noosa.LockProbe.group( this );
		for (int i=0; i < length; i++) {
			Gizmo g = members.get( i );
			if (g != null && g.exists && g.isVisible()) {
				g.draw();
			}
		}
	}
	
	@Override
	public synchronized void kill() { com.watabou.noosa.LockProbe.group( this );
		// A killed group keeps all its members,
		// but they get killed too
		for (int i=0; i < length; i++) {
			Gizmo g = members.get( i );
			if (g != null && g.exists) {
				g.kill();
			}
		}
		
		super.kill();
	}
	
	//모드: 바깥 패키지에서 자식을 하나씩 훑을 때 (마스터 비단 창의 단추 바꾸기)
	public synchronized Gizmo member( int i ) { com.watabou.noosa.LockProbe.group( this );
		return members.get( i );
	}

	public synchronized int indexOf( Gizmo g ) { com.watabou.noosa.LockProbe.group( this );
		return members.indexOf( g );
	}
	
	public synchronized Gizmo add( Gizmo g ) { com.watabou.noosa.LockProbe.group( this );
		
		if (g.parent == this) {
			return g;
		}
		
		if (g.parent != null) {
			g.parent.remove( g );
		}
		
		// Trying to find an empty space for a new member
		for (int i=0; i < length; i++) {
			if (members.get( i ) == null) {
				members.set( i, g );
				g.parent = this;
				return g;
			}
		}
		
		members.add( g );
		g.parent = this;
		length++;
		return g;
	}
	
	public synchronized Gizmo addToFront( Gizmo g){ com.watabou.noosa.LockProbe.group( this );

		if (g.parent == this) {
			return g;
		}

		if (g.parent != null) {
			g.parent.remove( g );
		}

		// Trying to find an empty space for a new member
		// starts from the front and never goes over a none-null element
		for (int i=length-1; i >= 0; i--) {
			if (members.get( i ) == null) {
				if (i == 0 || members.get(i - 1) != null) {
					members.set(i, g);
					g.parent = this;
					return g;
				}
			} else {
				break;
			}
		}

		members.add( g );
		g.parent = this;
		length++;
		return g;
	}
	
	public synchronized Gizmo addToBack( Gizmo g ) { com.watabou.noosa.LockProbe.group( this );
		
		if (g.parent == this) {
			sendToBack( g );
			return g;
		}
		
		if (g.parent != null) {
			g.parent.remove( g );
		}
		
		if (!members.isEmpty() && members.get( 0 ) == null) {
			members.set( 0, g );
			g.parent = this;
			return g;
		}
		
		members.add( 0, g );
		g.parent = this;
		length++;
		return g;
	}
	
	public synchronized Gizmo recycle( Class<? extends Gizmo> c ) { com.watabou.noosa.LockProbe.group( this );

		Gizmo g = getFirstAvailable( c );
		if (g != null) {
			
			return g;
			
		} else if (c == null) {
			
			return null;
			
		} else {
			
			g = Reflection.newInstance(c);
			if (g != null) {
				return add(g);
			}
			
		}
		
		return null;
	}
	
	// Fast removal - replacing with null
	//Mirror Pixel Dungeon: erased groups (particle trails and such) also give back the buffers of what is inside
	@Override
	public void killAndErase() {
		super.killAndErase();
		releaseBuffers();
	}

	public synchronized void releaseBuffers() { com.watabou.noosa.LockProbe.group( this );
		for (int i=0; i < length; i++) {
			Gizmo g = members.get( i );
			if (g instanceof Image)      ((Image) g).releaseBuffer();
			else if (g instanceof Group) ((Group) g).releaseBuffers();
		}
	}

	public synchronized Gizmo erase( Gizmo g ) { com.watabou.noosa.LockProbe.group( this );
		int index = members.indexOf( g );

		if (index != -1) {
			members.set( index, null );
			g.parent = null;
			return g;
		} else {
			return null;
		}
	}
	
	// Real removal
	public synchronized Gizmo remove( Gizmo g ) { com.watabou.noosa.LockProbe.group( this );
		if (members.remove( g )) {
			length--;
			g.parent = null;
			return g;
		} else {
			return null;
		}
	}
	
	public synchronized Gizmo replace( Gizmo oldOne, Gizmo newOne ) { com.watabou.noosa.LockProbe.group( this );
		int index = members.indexOf( oldOne );
		if (index != -1) {
			members.set( index, newOne );
			newOne.parent = this;
			oldOne.parent = null;
			return newOne;
		} else {
			return null;
		}
	}
	
	public synchronized Gizmo getFirstAvailable( Class<? extends Gizmo> c ) { com.watabou.noosa.LockProbe.group( this );
		
		for (int i=0; i < length; i++) {
			Gizmo g = members.get( i );
			if (g != null && !g.exists && ((c == null) || g.getClass() == c)) {
				return g;
			}
		}
		
		return null;
	}
	
	public synchronized int countLiving() { com.watabou.noosa.LockProbe.group( this );
		
		int count = 0;
		
		for (int i=0; i < length; i++) {
			Gizmo g = members.get( i );
			if (g != null && g.exists && g.alive) {
				count++;
			}
		}
		
		return count;
	}
	
	public synchronized int countDead() { com.watabou.noosa.LockProbe.group( this );
		
		int count = 0;
		
		for (int i=0; i < length; i++) {
			Gizmo g = members.get( i );
			if (g != null && !g.alive) {
				count++;
			}
		}
		
		return count;
	}
	
	public synchronized Gizmo random() { com.watabou.noosa.LockProbe.group( this );
		if (length > 0) {
			return members.get( Random.Int(length) );
		} else {
			return null;
		}
	}
	
	public synchronized void clear() { com.watabou.noosa.LockProbe.group( this );
		if (length == 0) return;
		for (int i=0; i < length; i++) {
			Gizmo g = members.get( i );
			if (g != null) {
				g.parent = null;
			}
		}
		members.clear();
		length = 0;
	}
	
	public synchronized Gizmo bringToFront( Gizmo g ) { com.watabou.noosa.LockProbe.group( this );
		if (members.contains( g )) {
			members.remove( g );
			members.add( g );
			return g;
		} else {
			return null;
		}
	}
	
	public synchronized Gizmo sendToBack( Gizmo g ) { com.watabou.noosa.LockProbe.group( this );
		if (members.contains( g )) {
			members.remove( g );
			members.add( 0, g );
			return g;
		} else {
			return null;
		}
	}

	public synchronized void sort(Comparator c){ com.watabou.noosa.LockProbe.group( this );
		//only sort if we aren't already sorted
		for (int i=0; i < length-1; i++) {
			if (c.compare(members.get(i), members.get(i+1)) > 0) {
				//Mirror Pixel Dungeon: sort a copy. If another thread moves something mid-sort, the order can contradict itself
				// and java throws, which would leave this list with missing or doubled members. It's sorted again on the next move.
				ArrayList<Gizmo> sorted = new ArrayList<>(members);
				try {
					Collections.sort(sorted, c);
				} catch (IllegalArgumentException e){
					return;
				}
				for (int j=0; j < sorted.size(); j++) members.set(j, sorted.get(j));
				return;
			}
		}
	}
}
